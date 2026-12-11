"""
Multilingual Transformer (XLM-RoBERTa-base) Fine-Tuning Pipeline
AI-BASED DIGITAL ARREST AND VOICE SCAM DETECTION

Fine-tunes FacebookAI/xlm-roberta-base for multilingual scam detection across:
- English, Hindi (Devanagari), Telugu (Native Script), and Hinglish (Romanized).

Features:
- Balanced class-weighted cross-entropy loss
- CPU-optimized fine-tuning (top 4 transformer layers + classification head)
- Dynamic token padding with sequence truncation (max 128 tokens)
- Validation Macro-F1 checkpointing (Best model saved to models/xlm_roberta/)
- Comprehensive held-out test evaluation + per-language performance breakdown
- Exports model, tokenizer, and evaluation metrics for real-time production inference
"""

import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Tuple, List

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

# Ensure UTF-8 console output
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(__file__).resolve().parent.parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
MODELS_DIR = BASE_DIR / "models"
OUTPUT_DIR = MODELS_DIR / "xlm_roberta"

MODEL_NAME = "FacebookAI/xlm-roberta-base"
MAX_LENGTH = 128
BATCH_SIZE = 16
LEARNING_RATE = 3e-5
NUM_EPOCHS = 3
WEIGHT_DECAY = 0.01
SEED = 42


def set_seed(seed: int = 42):
    import random
    import torch
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def compute_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, Any]:
    acc = float(accuracy_score(y_true, y_pred))
    prec_macro = float(precision_score(y_true, y_pred, average="macro", zero_division=0))
    prec_weighted = float(precision_score(y_true, y_pred, average="weighted", zero_division=0))
    rec_macro = float(recall_score(y_true, y_pred, average="macro", zero_division=0))
    rec_weighted = float(recall_score(y_true, y_pred, average="weighted", zero_division=0))
    f1_macro = float(f1_score(y_true, y_pred, average="macro", zero_division=0))
    f1_weighted = float(f1_score(y_true, y_pred, average="weighted", zero_division=0))
    cm = confusion_matrix(y_true, y_pred).tolist()

    return {
        "accuracy": acc,
        "precision_macro": prec_macro,
        "precision_weighted": prec_weighted,
        "recall_macro": rec_macro,
        "recall_weighted": rec_weighted,
        "f1_macro": f1_macro,
        "f1_weighted": f1_weighted,
        "confusion_matrix": cm,
    }


def compute_per_language_metrics(df: pd.DataFrame, y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, Dict[str, Any]]:
    results = {}
    languages = df["language"].unique()
    for lang in sorted(languages):
        mask = (df["language"] == lang).values
        sub_true = y_true[mask]
        sub_pred = y_pred[mask]
        if len(sub_true) == 0:
            continue
        results[lang] = {
            "samples": int(len(sub_true)),
            "accuracy": float(accuracy_score(sub_true, sub_pred)),
            "f1_macro": float(f1_score(sub_true, sub_pred, average="macro", zero_division=0)),
            "f1_weighted": float(f1_score(sub_true, sub_pred, average="weighted", zero_division=0)),
            "scam_count": int(np.sum(sub_true == 1)),
            "legit_count": int(np.sum(sub_true == 0)),
        }
    return results


class TextClassificationDataset:
    def __init__(self, texts: List[str], labels: List[int], tokenizer, max_length: int = 128):
        self.texts = texts
        self.labels = labels
        self.tokenizer = tokenizer
        self.max_length = max_length

    def __len__(self):
        return len(self.texts)

    def __getitem__(self, idx):
        import torch
        text = str(self.texts[idx])
        encoding = self.tokenizer(
            text,
            truncation=True,
            max_length=self.max_length,
            padding="max_length",
            return_tensors="pt",
        )
        item = {key: val.squeeze(0) for key, val in encoding.items()}
        item["labels"] = torch.tensor(self.labels[idx], dtype=torch.long)
        return item


def train_xlm_roberta(epochs: int = NUM_EPOCHS, freeze_lower_layers: bool = True):
    import torch
    import torch.nn as nn
    from torch.utils.data import DataLoader
    from transformers import (
        AutoModelForSequenceClassification,
        AutoTokenizer,
        get_linear_schedule_with_warmup,
    )

    set_seed(SEED)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("AI-BASED DIGITAL ARREST AND VOICE SCAM DETECTION")
    print("XLM-RoBERTa-base Multilingual Transformer Training Pipeline")
    print("=" * 70)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[*] Training Device: {device}")
    if device.type == "cpu":
        num_threads = torch.get_num_threads()
        print(f"[*] CPU Optimization: Utilizing {num_threads} PyTorch CPU threads.")

    # 1. Load Datasets
    train_path = PROCESSED_DIR / "train.csv"
    val_path = PROCESSED_DIR / "val.csv"
    test_path = PROCESSED_DIR / "test.csv"

    if not (train_path.exists() and val_path.exists() and test_path.exists()):
        raise FileNotFoundError("Processed datasets not found in data/processed/. Run clean_and_merge.py first.")

    train_df = pd.read_csv(train_path)
    val_df = pd.read_csv(val_path)
    test_df = pd.read_csv(test_path)

    print(f"[*] Datasets Loaded:")
    print(f"    Train: {len(train_df)} samples ({train_df['label'].value_counts().to_dict()})")
    print(f"    Val:   {len(val_df)} samples ({val_df['label'].value_counts().to_dict()})")
    print(f"    Test:  {len(test_df)} samples ({test_df['label'].value_counts().to_dict()})")

    # 2. Tokenizer & Model
    print(f"\n[*] Loading pretrained tokenizer and model: {MODEL_NAME}...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL_NAME,
        num_labels=2,
        id2label={0: "Legitimate", 1: "Scam"},
        label2id={"Legitimate": 0, "Scam": 1},
    )

    # Layer Freezing Optimization for fast, robust transfer learning on CPU
    if freeze_lower_layers:
        print("[*] Applying Layer Freezing Optimization for CPU Transfer Learning:")
        for param in model.roberta.embeddings.parameters():
            param.requires_grad = False
        # Freeze lower 8 layers (keep layers 8, 9, 10, 11 and classifier trainable)
        for layer in model.roberta.encoder.layer[:8]:
            for param in layer.parameters():
                param.requires_grad = False
        trainable_count = sum(p.numel() for p in model.parameters() if p.requires_grad)
        total_count = sum(p.numel() for p in model.parameters())
        print(f"    Frozen: Embeddings + Encoder Layers 0-7")
        print(f"    Active: Encoder Layers 8-11 + Classification Head")
        print(f"    Trainable Parameters: {trainable_count:,} / {total_count:,} ({trainable_count/total_count*100:.1f}%)")

    model.to(device)

    # 3. Datasets and DataLoaders
    train_texts = train_df["cleaned_text"].fillna("").tolist()
    train_labels = train_df["label"].astype(int).tolist()

    val_texts = val_df["cleaned_text"].fillna("").tolist()
    val_labels = val_df["label"].astype(int).tolist()

    test_texts = test_df["cleaned_text"].fillna("").tolist()
    test_labels = test_df["label"].astype(int).tolist()

    train_dataset = TextClassificationDataset(train_texts, train_labels, tokenizer, max_length=MAX_LENGTH)
    val_dataset = TextClassificationDataset(val_texts, val_labels, tokenizer, max_length=MAX_LENGTH)
    test_dataset = TextClassificationDataset(test_texts, test_labels, tokenizer, max_length=MAX_LENGTH)

    train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE, shuffle=False)
    test_loader = DataLoader(test_dataset, batch_size=BATCH_SIZE, shuffle=False)

    # 4. Balanced Class Weighting
    num_neg = sum(1 for y in train_labels if y == 0)
    num_pos = sum(1 for y in train_labels if y == 1)
    total_samples = len(train_labels)
    weight_0 = total_samples / (2.0 * num_neg) if num_neg > 0 else 1.0
    weight_1 = total_samples / (2.0 * num_pos) if num_pos > 0 else 1.0
    class_weights = torch.tensor([weight_0, weight_1], dtype=torch.float).to(device)
    loss_fn = nn.CrossEntropyLoss(weight=class_weights)
    print(f"[*] Balanced Class Weights: Legitimate (0)={weight_0:.3f}, Scam (1)={weight_1:.3f}")

    # 5. Optimizer & Scheduler
    trainable_params = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.AdamW(trainable_params, lr=LEARNING_RATE, weight_decay=WEIGHT_DECAY)
    total_steps = len(train_loader) * epochs
    warmup_steps = int(total_steps * 0.1)
    scheduler = get_linear_schedule_with_warmup(optimizer, num_warmup_steps=warmup_steps, num_training_steps=total_steps)

    print(f"[*] Training Parameters: Epochs={epochs}, Batch Size={BATCH_SIZE}, Total Steps={total_steps}, Warmup={warmup_steps}")

    # 6. Training Loop with Validation Checkpointing
    best_val_f1 = -1.0
    training_history = []
    start_train_time = time.time()

    for epoch in range(1, epochs + 1):
        epoch_start = time.time()
        model.train()
        total_loss = 0.0

        for step, batch in enumerate(train_loader, 1):
            input_ids = batch["input_ids"].to(device)
            attention_mask = batch["attention_mask"].to(device)
            labels = batch["labels"].to(device)

            optimizer.zero_grad()
            outputs = model(input_ids=input_ids, attention_mask=attention_mask)
            logits = outputs.logits
            loss = loss_fn(logits, labels)

            loss.backward()
            torch.nn.utils.clip_grad_norm_(trainable_params, max_norm=1.0)
            optimizer.step()
            scheduler.step()

            total_loss += loss.item()
            if step % 50 == 0 or step == len(train_loader):
                print(f"    Epoch {epoch}/{epochs} | Step {step}/{len(train_loader)} | Loss: {loss.item():.4f}")

        avg_train_loss = total_loss / len(train_loader)

        # Validation Evaluation
        model.eval()
        val_preds = []
        val_true = []
        val_loss = 0.0

        with torch.no_grad():
            for batch in val_loader:
                input_ids = batch["input_ids"].to(device)
                attention_mask = batch["attention_mask"].to(device)
                labels = batch["labels"].to(device)

                outputs = model(input_ids=input_ids, attention_mask=attention_mask)
                loss = loss_fn(outputs.logits, labels)
                val_loss += loss.item()

                preds = torch.argmax(outputs.logits, dim=1).cpu().numpy()
                val_preds.extend(preds)
                val_true.extend(labels.cpu().numpy())

        avg_val_loss = val_loss / len(val_loader)
        val_metrics = compute_metrics(np.array(val_true), np.array(val_preds))
        epoch_dur = time.time() - epoch_start

        print(f"\n[+] Epoch {epoch} Complete ({epoch_dur:.1f}s):")
        print(f"    Train Loss: {avg_train_loss:.4f} | Val Loss: {avg_val_loss:.4f}")
        print(f"    Val Accuracy:  {val_metrics['accuracy']*100:.2f}%")
        print(f"    Val Macro F1:  {val_metrics['f1_macro']*100:.2f}%")
        print(f"    Val Weighted F1: {val_metrics['f1_weighted']*100:.2f}%")

        training_history.append({
            "epoch": epoch,
            "train_loss": avg_train_loss,
            "val_loss": avg_val_loss,
            "val_metrics": val_metrics,
            "duration_seconds": epoch_dur,
        })

        # Save Best Model based on Validation Macro F1
        if val_metrics["f1_macro"] > best_val_f1:
            best_val_f1 = val_metrics["f1_macro"]
            print(f"    [*] New Best Model! Saving checkpoint to {OUTPUT_DIR}...")
            model.save_pretrained(OUTPUT_DIR)
            tokenizer.save_pretrained(OUTPUT_DIR)

    total_train_dur = time.time() - start_train_time
    print("\n" + "=" * 70)
    print(f"[+] XLM-RoBERTa Training Finished in {total_train_dur:.1f}s | Best Val Macro F1: {best_val_f1*100:.2f}%")
    print("=" * 70)

    # 7. Final Evaluation on Held-Out Test Set
    print("\n[*] Evaluating Best Checkpoint on Held-Out Test Set (N=726)...")
    best_model = AutoModelForSequenceClassification.from_pretrained(OUTPUT_DIR).to(device)
    best_model.eval()

    test_preds = []
    test_probs = []
    test_true = []
    test_latencies = []

    with torch.no_grad():
        for batch in test_loader:
            input_ids = batch["input_ids"].to(device)
            attention_mask = batch["attention_mask"].to(device)
            labels = batch["labels"].to(device)

            t0 = time.time()
            outputs = best_model(input_ids=input_ids, attention_mask=attention_mask)
            lat = (time.time() - t0) * 1000 / len(labels)
            test_latencies.append(lat)

            probs = torch.softmax(outputs.logits, dim=1).cpu().numpy()
            preds = np.argmax(probs, axis=1)

            test_preds.extend(preds)
            test_probs.extend(probs)
            test_true.extend(labels.cpu().numpy())

    y_test_true = np.array(test_true)
    y_test_pred = np.array(test_preds)
    test_metrics = compute_metrics(y_test_true, y_test_pred)
    per_lang_metrics = compute_per_language_metrics(test_df, y_test_true, y_test_pred)
    avg_test_latency_ms = float(np.mean(test_latencies))

    test_report_dict = classification_report(
        y_test_true, y_test_pred, target_names=["Legitimate", "Scam"], output_dict=True
    )

    print("\n" + "=" * 70)
    print("FINAL TEST EVALUATION: XLM-RoBERTa-base")
    print("=" * 70)
    print(f"Test Accuracy:           {test_metrics['accuracy']*100:.2f}%")
    print(f"Test Macro Precision:    {test_metrics['precision_macro']*100:.2f}%")
    print(f"Test Macro Recall:       {test_metrics['recall_macro']*100:.2f}%")
    print(f"Test Macro F1:           {test_metrics['f1_macro']*100:.2f}%")
    print(f"Test Weighted F1:        {test_metrics['f1_weighted']*100:.2f}%")
    print(f"Avg Inference Latency:   {avg_test_latency_ms:.2f} ms/sample")
    print("\nClassification Report (Test Set):")
    print(classification_report(y_test_true, y_test_pred, target_names=["Legitimate", "Scam"]))

    print("\nPer-Language Performance Breakdown (Test Set):")
    for lang, lm in per_lang_metrics.items():
        print(f"  {lang.capitalize():<10} | Samples: {lm['samples']:<4} | Accuracy: {lm['accuracy']*100:.2f}% | Macro F1: {lm['f1_macro']*100:.2f}%")

    # 8. Export Metadata & Metrics
    meta = {
        "model_name": "FacebookAI/xlm-roberta-base",
        "timestamp": datetime.now().isoformat(),
        "task": "binary_scam_detection",
        "max_length": MAX_LENGTH,
        "batch_size": BATCH_SIZE,
        "epochs": epochs,
        "best_val_macro_f1": best_val_f1,
        "test_metrics": test_metrics,
        "test_report": test_report_dict,
        "per_language_metrics": per_lang_metrics,
        "avg_latency_ms": avg_test_latency_ms,
        "training_history": training_history,
        "total_training_duration_seconds": total_train_dur,
    }

    meta_file = OUTPUT_DIR / "evaluation_metrics.json"
    with open(meta_file, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    print(f"\n[+] Saved XLM-RoBERTa evaluation metrics: {meta_file}")
    return meta


if __name__ == "__main__":
    train_xlm_roberta()
