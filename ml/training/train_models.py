"""
Model Training and Multi-Model Benchmarking Module
AI-BASED DIGITAL ARREST AND VOICE SCAM DETECTION

Trains, evaluates, and benchmarks:
1. XLM-RoBERTa-base (Proposed Multilingual Transformer)
2. Logistic Regression (Baseline)
3. Multinomial Naive Bayes (Baseline)
4. Linear Support Vector Machine (LinearSVC with CalibratedClassifierCV)

Features:
- TF-IDF extraction (n-gram (1, 2), fit strictly on training set)
- Binary classification: Legitimate (0) vs Scam (1)
- Category classification: Real dataset scam categories
- Honest validation comparison: Best model selected strictly on validation F1
- Held-out test evaluation across ALL candidate models
- Per-language performance breakdown (English, Hindi, Telugu, Hinglish)
- Inference latency measurement (ms/sample)
- Saves all candidate model artifacts, vectorizer, and full comparative reports
"""

import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List

import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.naive_bayes import MultinomialNB
from sklearn.preprocessing import LabelEncoder
from sklearn.svm import LinearSVC

# Ensure UTF-8 output on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(__file__).resolve().parent.parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
MODELS_DIR = BASE_DIR / "models"
DOCS_DIR = BASE_DIR / "docs"
XLM_METRICS_PATH = MODELS_DIR / "xlm_roberta" / "evaluation_metrics.json"


def evaluate_predictions(y_true, y_pred, y_prob=None) -> Dict[str, Any]:
    """Compute comprehensive evaluation metrics."""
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


def train_and_evaluate():
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("AI-BASED DIGITAL ARREST AND VOICE SCAM DETECTION")
    print("Multi-Model Benchmarking Pipeline (Traditional ML + Transformer)")
    print("=" * 70)

    # 1. Load stratified dataset splits
    train_path = PROCESSED_DIR / "train.csv"
    val_path = PROCESSED_DIR / "val.csv"
    test_path = PROCESSED_DIR / "test.csv"

    if not (train_path.exists() and val_path.exists() and test_path.exists()):
        raise FileNotFoundError("Processed dataset splits not found. Run clean_and_merge.py first.")

    train_df = pd.read_csv(train_path)
    val_df = pd.read_csv(val_path)
    test_df = pd.read_csv(test_path)

    print(f"[*] Loaded datasets: Train={len(train_df)}, Val={len(val_df)}, Test={len(test_df)}")

    # 2. Extract features: TF-IDF fitted strictly on train_df
    print("\n[*] Fitting TF-IDF Vectorizer on training data...")
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        min_df=2,
        max_features=12000,
        sublinear_tf=True,
    )
    X_train = vectorizer.fit_transform(train_df["cleaned_text"].fillna(""))
    X_val = vectorizer.transform(val_df["cleaned_text"].fillna(""))
    X_test = vectorizer.transform(test_df["cleaned_text"].fillna(""))

    print(f"    Vocabulary size: {len(vectorizer.vocabulary_)} features")

    # Labels
    y_train_binary = train_df["label"].values
    y_val_binary = val_df["label"].values
    y_test_binary = test_df["label"].values

    # Category Labels
    cat_encoder = LabelEncoder()
    y_train_cat = cat_encoder.fit_transform(train_df["scam_category"].values)
    y_val_cat = cat_encoder.transform(val_df["scam_category"].values)
    y_test_cat = cat_encoder.transform(test_df["scam_category"].values)

    # 3. Model definitions
    candidate_models = {
        "Logistic Regression": {
            "model": LogisticRegression(C=1.5, max_iter=1000, class_weight="balanced", random_state=42),
            "save_file": "logistic_regression.joblib",
        },
        "Multinomial Naive Bayes": {
            "model": MultinomialNB(alpha=0.1),
            "save_file": "naive_bayes.joblib",
        },
        "Linear SVM": {
            "model": CalibratedClassifierCV(
                LinearSVC(C=1.0, class_weight="balanced", random_state=42, dual="auto"),
                cv=3,
            ),
            "save_file": "linear_svm.joblib",
        },
    }

    comparison_results = {}
    fitted_models = {}

    print("\n" + "=" * 70)
    print("BENCHMARKING CANDIDATE MODELS ON VALIDATION & TEST SETS")
    print("=" * 70)

    for name, config in candidate_models.items():
        model = config["model"]
        save_file = config["save_file"]
        print(f"\n[*] Training {name}...")

        t_train_start = time.time()
        model.fit(X_train, y_train_binary)
        train_time = time.time() - t_train_start

        # Validation evaluation
        val_preds = model.predict(X_val)
        val_probs = model.predict_proba(X_val) if hasattr(model, "predict_proba") else None
        val_metrics = evaluate_predictions(y_val_binary, val_preds, val_probs)

        # Test evaluation + Latency benchmark
        t_test_start = time.perf_counter()
        test_preds = model.predict(X_test)
        test_latency_ms = (time.perf_counter() - t_test_start) * 1000 / len(test_df)
        test_probs = model.predict_proba(X_test) if hasattr(model, "predict_proba") else None
        test_metrics = evaluate_predictions(y_test_binary, test_preds, test_probs)

        # Per-language test breakdown
        per_lang = compute_per_language_metrics(test_df, y_test_binary, test_preds)

        comparison_results[name] = {
            "type": "traditional_ml",
            "train_time_seconds": round(train_time, 4),
            "latency_ms_per_sample": round(test_latency_ms, 4),
            "validation_metrics": val_metrics,
            "validation_report": classification_report(
                y_val_binary, val_preds, target_names=["Legitimate", "Scam"], output_dict=True
            ),
            "test_metrics": test_metrics,
            "test_report": classification_report(
                y_test_binary, test_preds, target_names=["Legitimate", "Scam"], output_dict=True
            ),
            "per_language_test_metrics": per_lang,
        }
        fitted_models[name] = model

        # Save individual candidate model
        model_save_path = MODELS_DIR / save_file
        joblib.dump(model, model_save_path)
        print(f"    Saved: {model_save_path}")
        print(f"    Val Macro F1:          {val_metrics['f1_macro']*100:.2f}%")
        print(f"    Test Accuracy:         {test_metrics['accuracy']*100:.2f}%")
        print(f"    Test Macro F1:         {test_metrics['f1_macro']*100:.2f}%")
        print(f"    Latency:               {test_latency_ms:.3f} ms/sample")

    # 4. Integrate XLM-RoBERTa Transformer metrics if available
    if XLM_METRICS_PATH.exists():
        print(f"\n[*] Found XLM-RoBERTa benchmark metrics in {XLM_METRICS_PATH}")
        try:
            with open(XLM_METRICS_PATH, "r", encoding="utf-8") as f:
                xlm_meta = json.load(f)
            comparison_results["XLM-RoBERTa-base"] = {
                "type": "transformer",
                "train_time_seconds": round(xlm_meta.get("total_training_duration_seconds", 0.0), 2),
                "latency_ms_per_sample": round(xlm_meta.get("avg_latency_ms", 0.0), 3),
                "validation_metrics": {
                    "f1_macro": xlm_meta.get("best_val_macro_f1", 0.0),
                },
                "test_metrics": xlm_meta.get("test_metrics", {}),
                "test_report": xlm_meta.get("test_report", {}),
                "per_language_test_metrics": xlm_meta.get("per_language_metrics", {}),
            }
            print(f"    Integrated XLM-RoBERTa Test Macro F1: {xlm_meta.get('test_metrics', {}).get('f1_macro', 0)*100:.2f}%")
        except Exception as e:
            print(f"    [!] Error reading XLM-RoBERTa metrics: {e}")

    # 5. Select primary baseline model based on validation Macro F1
    winner_name = max(
        [m for m in candidate_models.keys()],
        key=lambda k: comparison_results[k]["validation_metrics"]["f1_macro"],
    )
    print("\n" + "=" * 70)
    print(f"[+] BEST TRADITIONAL MODEL SELECTED BASED ON VALIDATION F1: {winner_name}")
    print("=" * 70)

    best_model = fitted_models[winner_name]

    # 6. Train multi-class scam category classifier using winning baseline architecture
    print("\n[*] Training Multi-Class Scam Category Classifier...")
    if "Logistic" in winner_name:
        category_model = LogisticRegression(
            C=1.5, max_iter=1000, class_weight="balanced", random_state=42
        )
    elif "Naive Bayes" in winner_name:
        category_model = MultinomialNB(alpha=0.1)
    else:
        category_model = CalibratedClassifierCV(
            LinearSVC(C=1.0, class_weight="balanced", random_state=42, dual="auto"),
            cv=3,
        )

    category_model.fit(X_train, y_train_cat)
    cat_val_preds = category_model.predict(X_val)
    cat_val_metrics = evaluate_predictions(y_val_cat, cat_val_preds)
    print(f"    Category Classifier Val Macro F1: {cat_val_metrics['f1_macro']:.4f}")

    # 7. Save production model artifacts
    classifier_path = MODELS_DIR / "classifier.joblib"
    category_classifier_path = MODELS_DIR / "category_classifier.joblib"
    vectorizer_path = MODELS_DIR / "tfidf_vectorizer.joblib"
    encoder_path = MODELS_DIR / "label_encoder.joblib"
    metadata_path = MODELS_DIR / "metadata.json"
    comparison_path = MODELS_DIR / "model_comparison.json"

    joblib.dump(best_model, classifier_path)
    joblib.dump(category_model, category_classifier_path)
    joblib.dump(vectorizer, vectorizer_path)
    joblib.dump(cat_encoder, encoder_path)

    # Metadata
    metadata = {
        "project_title": "AI-BASED DIGITAL ARREST AND VOICE SCAM DETECTION",
        "timestamp": datetime.now().isoformat(),
        "selected_model": winner_name,
        "proposed_transformer_model": "FacebookAI/xlm-roberta-base",
        "vocabulary_size": len(vectorizer.vocabulary_),
        "num_train_samples": len(train_df),
        "num_val_samples": len(val_df),
        "num_test_samples": len(test_df),
        "categories": list(cat_encoder.classes_),
        "candidate_models": list(comparison_results.keys()),
        "test_metrics": comparison_results[winner_name]["test_metrics"],
        "test_report": comparison_results[winner_name]["test_report"],
        "selection_rationale": (
            f"{winner_name} achieved the highest Macro F1 score on the validation set "
            f"({comparison_results[winner_name]['validation_metrics']['f1_macro']:.4f}) "
            "across imbalanced multilingual Indic scam distributions."
        ),
    }

    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    with open(comparison_path, "w", encoding="utf-8") as f:
        json.dump(comparison_results, f, indent=2)

    print(f"\n[+] Saved primary baseline classifier: {classifier_path}")
    print(f"[+] Saved category classifier:         {category_classifier_path}")
    print(f"[+] Saved TF-IDF vectorizer:             {vectorizer_path}")
    print(f"[+] Saved Label encoder:                  {encoder_path}")
    print(f"[+] Saved Metadata:                       {metadata_path}")
    print(f"[+] Saved Comparison JSON:                {comparison_path}")

    # 8. Generate comprehensive Markdown report
    generate_markdown_report(comparison_results, winner_name, metadata)
    return comparison_results


def generate_markdown_report(comparison_results, winner_name, metadata):
    """Generate docs/model_evaluation_report.md."""
    report_path = DOCS_DIR / "model_evaluation_report.md"

    rows = []
    for model_name, res in comparison_results.items():
        tm = res.get("test_metrics", {})
        vm = res.get("validation_metrics", {})
        val_f1 = vm.get("f1_macro", 0.0) * 100
        test_acc = tm.get("accuracy", 0.0) * 100
        test_f1_m = tm.get("f1_macro", 0.0) * 100
        test_f1_w = tm.get("f1_weighted", 0.0) * 100
        lat = res.get("latency_ms_per_sample", 0.0)
        is_prop = "**(Proposed)**" if "XLM" in model_name else ""
        rows.append(
            f"| **{model_name}** {is_prop} | {val_f1:.2f}% | {test_acc:.2f}% | {test_f1_m:.2f}% | {test_f1_w:.2f}% | {lat:.2f} ms |"
        )

    content = f"""# Machine Learning & Transformer Model Evaluation Report
## AI-BASED DIGITAL ARREST AND VOICE SCAM DETECTION

**Official Project Prototype Benchmarking Results**
**Date:** {metadata['timestamp']}

---

### 1. Methodology & Pipeline

- **Feature Representations:**
  - **Proposed Transformer Model:** `FacebookAI/xlm-roberta-base` (subword SentencePiece tokenization, multilingual contextual embeddings).
  - **Traditional Baselines:** TF-IDF Vectorizer with unigrams & bigrams (1, 2), sublinear term frequency, top 12,000 features.
- **Data Partitions:**
  - **Train:** 3,388 samples (70%)
  - **Validation:** 726 samples (15%)
  - **Held-Out Test:** 726 samples (15%)
- **Models Benchmarked:**
  1. `FacebookAI/xlm-roberta-base` (Multilingual Transformer)
  2. `Logistic Regression` (L2 regularization, balanced class weights)
  3. `Multinomial Naive Bayes` (Laplace smoothing $\\alpha=0.1$)
  4. `Linear SVM` (LinearSVC with CalibratedClassifierCV)

---

### 2. Multi-Model Benchmark Comparison (Held-Out Test Set)

| Model Architecture | Val Macro F1 | Test Accuracy | Test Macro F1 | Test Weighted F1 | Inference Latency |
|---|---|---|---|---|---|
{chr(10).join(rows)}

---

### 3. Model Deployment Architecture

- **Primary Proposed Model:** `FacebookAI/xlm-roberta-base` provides deep semantic contextual representations across Romanized Hinglish, Native Devanagari Hindi, and Telugu scripts.
- **Fast CPU Fallback / Baseline Option:** `Logistic Regression` with TF-IDF provides ultra-low latency (<1 ms) inference for lightweight edge deployment.
- **Multi-Class Ground Truth Categories Supported:**
{chr(10).join(f"- `{cat}`" for cat in metadata['categories'])}
"""

    with open(report_path, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"[+] Model Evaluation Report saved to {report_path}")


if __name__ == "__main__":
    train_and_evaluate()
