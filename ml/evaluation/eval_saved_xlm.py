import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Any

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from transformers import AutoModelForSequenceClassification, AutoTokenizer

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(__file__).resolve().parent.parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
MODELS_DIR = BASE_DIR / "models"
XLM_DIR = MODELS_DIR / "xlm_roberta"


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


def evaluate_xlm_checkpoint():
    print("=" * 70)
    print("Evaluating Fine-Tuned XLM-RoBERTa Checkpoint on Held-Out Test Set")
    print("=" * 70)

    val_path = PROCESSED_DIR / "val.csv"
    test_path = PROCESSED_DIR / "test.csv"
    val_df = pd.read_csv(val_path)
    test_df = pd.read_csv(test_path)

    print(f"[*] Loading fine-tuned model and tokenizer from {XLM_DIR}...")
    tokenizer = AutoTokenizer.from_pretrained(str(XLM_DIR))
    model = AutoModelForSequenceClassification.from_pretrained(str(XLM_DIR))
    model.eval()

    device = torch.device("cpu")
    model.to(device)

    # 1. Validation Evaluation
    print("\n[*] Evaluating on Validation Set (N=726)...")
    val_texts = val_df["cleaned_text"].fillna("").tolist()
    val_labels = val_df["label"].astype(int).values

    val_preds = []
    val_probs = []
    batch_size = 32

    with torch.no_grad():
        for i in range(0, len(val_texts), batch_size):
            batch_texts = val_texts[i : i + batch_size]
            inputs = tokenizer(batch_texts, padding=True, truncation=True, max_length=128, return_tensors="pt")
            outputs = model(**inputs)
            probs = torch.softmax(outputs.logits, dim=1).cpu().numpy()
            preds = np.argmax(probs, axis=1)
            val_preds.extend(preds)
            val_probs.extend(probs)

    y_val_pred = np.array(val_preds)
    val_metrics = compute_metrics(val_labels, y_val_pred)
    print(f"    Val Accuracy:  {val_metrics['accuracy']*100:.2f}%")
    print(f"    Val Macro F1:  {val_metrics['f1_macro']*100:.2f}%")

    # 2. Test Evaluation + Latency
    print("\n[*] Evaluating on Held-Out Test Set (N=726)...")
    test_texts = test_df["cleaned_text"].fillna("").tolist()
    test_labels = test_df["label"].astype(int).values

    test_preds = []
    test_probs = []
    latencies = []

    with torch.no_grad():
        for i in range(0, len(test_texts), batch_size):
            batch_texts = test_texts[i : i + batch_size]
            t0 = time.perf_counter()
            inputs = tokenizer(batch_texts, padding=True, truncation=True, max_length=128, return_tensors="pt")
            outputs = model(**inputs)
            lat = (time.perf_counter() - t0) * 1000 / len(batch_texts)
            latencies.append(lat)

            probs = torch.softmax(outputs.logits, dim=1).cpu().numpy()
            preds = np.argmax(probs, axis=1)
            test_preds.extend(preds)
            test_probs.extend(probs)

    y_test_pred = np.array(test_preds)
    test_metrics = compute_metrics(test_labels, y_test_pred)
    per_lang = compute_per_language_metrics(test_df, test_labels, y_test_pred)
    avg_latency = float(np.mean(latencies))

    test_report_dict = classification_report(
        test_labels, y_test_pred, target_names=["Legitimate", "Scam"], output_dict=True
    )

    print("\n" + "=" * 70)
    print("XLM-RoBERTa-base Held-Out Test Results:")
    print("=" * 70)
    print(f"Test Accuracy:           {test_metrics['accuracy']*100:.2f}%")
    print(f"Test Macro Precision:    {test_metrics['precision_macro']*100:.2f}%")
    print(f"Test Macro Recall:       {test_metrics['recall_macro']*100:.2f}%")
    print(f"Test Macro F1:           {test_metrics['f1_macro']*100:.2f}%")
    print(f"Test Weighted F1:        {test_metrics['f1_weighted']*100:.2f}%")
    print(f"Inference Latency:       {avg_latency:.2f} ms/sample")
    print("\nPer-Language Performance Breakdown:")
    for lang, lm in per_lang.items():
        print(f"  {lang.capitalize():<10} | Samples: {lm['samples']:<4} | Accuracy: {lm['accuracy']*100:.2f}% | Macro F1: {lm['f1_macro']*100:.2f}%")

    # Save metrics JSON
    meta = {
        "model_name": "FacebookAI/xlm-roberta-base",
        "timestamp": datetime.now().isoformat(),
        "task": "binary_scam_detection",
        "best_val_macro_f1": val_metrics["f1_macro"],
        "validation_metrics": val_metrics,
        "test_metrics": test_metrics,
        "test_report": test_report_dict,
        "per_language_metrics": per_lang,
        "avg_latency_ms": round(avg_latency, 3),
    }

    metrics_file = XLM_DIR / "evaluation_metrics.json"
    with open(metrics_file, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print(f"\n[+] Saved evaluation metrics to {metrics_file}")

    return meta


if __name__ == "__main__":
    evaluate_xlm_checkpoint()
