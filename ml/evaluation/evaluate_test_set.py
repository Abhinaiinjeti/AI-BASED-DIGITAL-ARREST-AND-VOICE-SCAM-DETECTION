"""
Model Evaluation and Confusion Matrix Generation Script
AI-BASED DIGITAL ARREST AND VOICE SCAM DETECTION

Evaluates the actual trained model on the actual held-out test dataset (data/processed/test.csv).
Uses the exact same preprocessing and vectorization pipeline used by the application.
Generates:
1. results/confusion_matrix.png (Binary classification: Legitimate vs Scam)
2. results/evaluation_metrics.json
3. results/classification_report.txt
4. results/confusion_matrix.csv
5. results/category_confusion_matrix.png (Scam categories)
6. results/category_confusion_matrix.csv
7. results/category_classification_report.txt
8. results/category_evaluation_metrics.json
"""

import json
import os
import sys
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend for headless execution
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

# Ensure UTF-8 output on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

MODELS_DIR = BASE_DIR / "models"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
RESULTS_DIR = BASE_DIR / "results"


def run_evaluation():
    print("=" * 70)
    print("AI-BASED DIGITAL ARREST AND VOICE SCAM DETECTION")
    print("Official Model Evaluation & Confusion Matrix Generation")
    print("=" * 70)

    # 1. Verify existence of required trained artifacts and test dataset
    classifier_path = MODELS_DIR / "classifier.joblib"
    vectorizer_path = MODELS_DIR / "tfidf_vectorizer.joblib"
    category_classifier_path = MODELS_DIR / "category_classifier.joblib"
    label_encoder_path = MODELS_DIR / "label_encoder.joblib"
    metadata_path = MODELS_DIR / "metadata.json"
    test_csv_path = PROCESSED_DIR / "test.csv"

    missing = []
    if not classifier_path.exists():
        missing.append(str(classifier_path))
    if not vectorizer_path.exists():
        missing.append(str(vectorizer_path))
    if not test_csv_path.exists():
        missing.append(str(test_csv_path))

    if missing:
        print(f"[!] ERROR: Missing critical project artifacts:\n" + "\n".join(f"    - {m}" for m in missing))
        sys.exit(1)

    # Ensure results directory exists
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # 2. Load trained model & vectorizer
    print("\n[+] Loading trained production artifacts:")
    classifier = joblib.load(classifier_path)
    vectorizer = joblib.load(vectorizer_path)
    print(f"    Primary Classifier: {type(classifier).__name__} ({classifier_path})")
    print(f"    TF-IDF Vectorizer:  {len(vectorizer.vocabulary_)} features ({vectorizer_path})")

    category_classifier = None
    label_encoder = None
    if category_classifier_path.exists() and label_encoder_path.exists():
        category_classifier = joblib.load(category_classifier_path)
        label_encoder = joblib.load(label_encoder_path)
        print(f"    Category Classifier:{type(category_classifier).__name__} ({category_classifier_path})")
        print(f"    Label Encoder:      {len(label_encoder.classes_)} categories ({label_encoder_path})")

    # 3. Load actual test dataset
    test_df = pd.read_csv(test_csv_path)
    num_samples = len(test_df)
    print(f"\n[+] Loaded Held-Out Test Dataset:")
    print(f"    Dataset Path:       {test_csv_path}")
    print(f"    Number of samples:  {num_samples}")

    # Use raw text transformed with TextPreprocessor or cleaned_text column
    from ml.preprocessing.pipeline import TextPreprocessor
    preprocessor = TextPreprocessor()
    
    # Verify cleaned_text consistency with TextPreprocessor
    test_texts = [preprocessor.clean_text(t) for t in test_df["text"]]
    X_test = vectorizer.transform(test_texts)

    # Actual Ground Truth Binary Labels (0 = Legitimate, 1 = Scam)
    y_test_binary = test_df["label"].values.astype(int)
    class_names = ["Legitimate", "Scam"]

    # 4. Generate Predictions from trained model
    y_pred_binary = classifier.predict(X_test).astype(int)

    # Compute binary evaluation metrics
    acc = float(accuracy_score(y_test_binary, y_pred_binary))
    prec_macro = float(precision_score(y_test_binary, y_pred_binary, average="macro", zero_division=0))
    prec_weighted = float(precision_score(y_test_binary, y_pred_binary, average="weighted", zero_division=0))
    rec_macro = float(recall_score(y_test_binary, y_pred_binary, average="macro", zero_division=0))
    rec_weighted = float(recall_score(y_test_binary, y_pred_binary, average="weighted", zero_division=0))
    f1_macro = float(f1_score(y_test_binary, y_pred_binary, average="macro", zero_division=0))
    f1_weighted = float(f1_score(y_test_binary, y_pred_binary, average="weighted", zero_division=0))
    cm_binary = confusion_matrix(y_test_binary, y_pred_binary, labels=[0, 1])

    report_text = classification_report(
        y_test_binary, y_pred_binary, target_names=class_names, digits=4
    )
    report_dict = classification_report(
        y_test_binary, y_pred_binary, target_names=class_names, output_dict=True
    )

    # 5. Print required outputs in terminal
    print("\n" + "=" * 70)
    print("TERMINAL EVALUATION OUTPUT")
    print("=" * 70)
    print(f"1. Number of test samples: {num_samples}")
    print(f"2. Class names:           {class_names}")
    print(f"3. Confusion matrix:\n")
    print(f"                  Predicted {class_names[0]}    Predicted {class_names[1]}")
    print(f"Actual {class_names[0]}:           {cm_binary[0, 0]:<6}                {cm_binary[0, 1]:<6}")
    print(f"Actual {class_names[1]}:                {cm_binary[1, 0]:<6}                {cm_binary[1, 1]:<6}")
    print(f"\n   Raw Matrix Array:\n{cm_binary}")
    print(f"\n4. Accuracy:               {acc:.4f} ({acc*100:.2f}%)")
    print(f"5. Precision (Macro):      {prec_macro:.4f} ({prec_macro*100:.2f}%)")
    print(f"   Precision (Weighted):   {prec_weighted:.4f} ({prec_weighted*100:.2f}%)")
    print(f"6. Recall (Macro):         {rec_macro:.4f} ({rec_macro*100:.2f}%)")
    print(f"   Recall (Weighted):      {rec_weighted:.4f} ({rec_weighted*100:.2f}%)")
    print(f"7. F1-score (Macro):       {f1_macro:.4f} ({f1_macro*100:.2f}%)")
    print(f"   F1-score (Weighted):    {f1_weighted:.4f} ({f1_weighted*100:.2f}%)")
    print(f"\n8. Full classification report:\n")
    print(report_text)
    print("=" * 70)

    # 6. Save results/confusion_matrix.png
    fig, ax = plt.subplots(figsize=(7, 6), dpi=300)
    disp = ConfusionMatrixDisplay(confusion_matrix=cm_binary, display_labels=class_names)
    disp.plot(
        cmap="Blues",
        ax=ax,
        values_format="d",
        colorbar=True,
    )
    ax.set_xlabel("Predicted Label", fontsize=12, fontweight="bold", labelpad=10)
    ax.set_ylabel("True Label", fontsize=12, fontweight="bold", labelpad=10)
    ax.set_title(
        "AI-Based Digital Arrest and Voice Scam Detection\nActual Confusion Matrix (Test Split: N=726)",
        fontsize=13,
        fontweight="bold",
        pad=15,
    )
    # Add annotations detailing classes
    plt.tight_layout()
    cm_png_path = RESULTS_DIR / "confusion_matrix.png"
    plt.savefig(cm_png_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"[+] Saved confusion matrix plot:        {cm_png_path}")

    # 7. Save results/confusion_matrix.csv
    cm_df = pd.DataFrame(
        cm_binary,
        index=[f"Actual {name}" for name in class_names],
        columns=[f"Predicted {name}" for name in class_names],
    )
    cm_csv_path = RESULTS_DIR / "confusion_matrix.csv"
    cm_df.to_csv(cm_csv_path, index=True, index_label="True Label")
    print(f"[+] Saved raw confusion matrix CSV:     {cm_csv_path}")

    # 8. Save results/classification_report.txt
    report_txt_path = RESULTS_DIR / "classification_report.txt"
    with open(report_txt_path, "w", encoding="utf-8") as f:
        f.write("AI-BASED DIGITAL ARREST AND VOICE SCAM DETECTION\n")
        f.write("TEST SET CLASSIFICATION REPORT\n")
        f.write(f"Model: {type(classifier).__name__}\n")
        f.write(f"Test Samples: {num_samples}\n")
        f.write("=" * 60 + "\n\n")
        f.write(report_text)
    print(f"[+] Saved classification report TXT:    {report_txt_path}")

    # 9. Save results/evaluation_metrics.json
    metrics_json = {
        "model": type(classifier).__name__,
        "dataset": "Held-Out Test Set (data/processed/test.csv)",
        "num_test_samples": num_samples,
        "class_names": class_names,
        "accuracy": acc,
        "precision_macro": prec_macro,
        "precision_weighted": prec_weighted,
        "recall_macro": rec_macro,
        "recall_weighted": rec_weighted,
        "f1_macro": f1_macro,
        "f1_weighted": f1_weighted,
        "confusion_matrix": cm_binary.tolist(),
        "per_class": {
            class_names[0]: {
                "precision": report_dict[class_names[0]]["precision"],
                "recall": report_dict[class_names[0]]["recall"],
                "f1_score": report_dict[class_names[0]]["f1-score"],
                "support": int(report_dict[class_names[0]]["support"]),
            },
            class_names[1]: {
                "precision": report_dict[class_names[1]]["precision"],
                "recall": report_dict[class_names[1]]["recall"],
                "f1_score": report_dict[class_names[1]]["f1-score"],
                "support": int(report_dict[class_names[1]]["support"]),
            },
        },
    }
    metrics_json_path = RESULTS_DIR / "evaluation_metrics.json"
    with open(metrics_json_path, "w", encoding="utf-8") as f:
        json.dump(metrics_json, f, indent=2)
    print(f"[+] Saved evaluation metrics JSON:      {metrics_json_path}")

    # 10. Multi-class Category Classifier Evaluation (Bonus Companion)
    if category_classifier is not None and label_encoder is not None:
        y_test_cat = label_encoder.transform(test_df["scam_category"])
        y_pred_cat = category_classifier.predict(X_test)
        cat_classes = list(label_encoder.classes_)

        cat_acc = float(accuracy_score(y_test_cat, y_pred_cat))
        cat_prec_macro = float(precision_score(y_test_cat, y_pred_cat, average="macro", zero_division=0))
        cat_rec_macro = float(recall_score(y_test_cat, y_pred_cat, average="macro", zero_division=0))
        cat_f1_macro = float(f1_score(y_test_cat, y_pred_cat, average="macro", zero_division=0))
        cat_f1_weighted = float(f1_score(y_test_cat, y_pred_cat, average="weighted", zero_division=0))
        cat_cm = confusion_matrix(y_test_cat, y_pred_cat, labels=range(len(cat_classes)))

        cat_report_text = classification_report(
            y_test_cat, y_pred_cat, target_names=cat_classes, digits=4, zero_division=0
        )
        cat_report_dict = classification_report(
            y_test_cat, y_pred_cat, target_names=cat_classes, output_dict=True, zero_division=0
        )

        # Plot multi-class confusion matrix
        fig, ax = plt.subplots(figsize=(12, 10), dpi=300)
        disp_cat = ConfusionMatrixDisplay(confusion_matrix=cat_cm, display_labels=cat_classes)
        disp_cat.plot(cmap="Blues", ax=ax, values_format="d", colorbar=True, xticks_rotation=45)
        ax.set_xlabel("Predicted Label", fontsize=12, fontweight="bold", labelpad=10)
        ax.set_ylabel("True Label", fontsize=12, fontweight="bold", labelpad=10)
        ax.set_title(
            "Multi-Class Scam Category Confusion Matrix\n(Including Digital Arrest, Telecom Fraud, KYC, etc. - N=726)",
            fontsize=13,
            fontweight="bold",
            pad=15,
        )
        plt.tight_layout()
        cat_cm_png = RESULTS_DIR / "category_confusion_matrix.png"
        plt.savefig(cat_cm_png, dpi=300, bbox_inches="tight")
        plt.close(fig)

        # Save Category CSV
        cat_cm_df = pd.DataFrame(
            cat_cm,
            index=[f"Actual_{c}" for c in cat_classes],
            columns=[f"Pred_{c}" for c in cat_classes],
        )
        cat_cm_csv = RESULTS_DIR / "category_confusion_matrix.csv"
        cat_cm_df.to_csv(cat_cm_csv, index=True, index_label="True Label")

        # Save Category TXT report
        cat_report_txt = RESULTS_DIR / "category_classification_report.txt"
        with open(cat_report_txt, "w", encoding="utf-8") as f:
            f.write("AI-BASED DIGITAL ARREST AND VOICE SCAM DETECTION\n")
            f.write("MULTI-CLASS SCAM CATEGORY CLASSIFICATION REPORT\n")
            f.write("=" * 60 + "\n\n")
            f.write(cat_report_text)

        # Save Category JSON
        cat_metrics_json = {
            "model": type(category_classifier).__name__,
            "num_test_samples": num_samples,
            "classes": cat_classes,
            "accuracy": cat_acc,
            "precision_macro": cat_prec_macro,
            "recall_macro": cat_rec_macro,
            "f1_macro": cat_f1_macro,
            "f1_weighted": cat_f1_weighted,
            "confusion_matrix": cat_cm.tolist(),
        }
        cat_json_path = RESULTS_DIR / "category_evaluation_metrics.json"
        with open(cat_json_path, "w", encoding="utf-8") as f:
            json.dump(cat_metrics_json, f, indent=2)

        print(f"[+] Saved category confusion matrix plot: {cat_cm_png}")
        print(f"[+] Saved category confusion matrix CSV:  {cat_cm_csv}")
        print(f"[+] Saved category classification report: {cat_report_txt}")
        print(f"[+] Saved category evaluation JSON:       {cat_json_path}")

    print("\n[+] Model evaluation and confusion matrix generation completed successfully.")


if __name__ == "__main__":
    run_evaluation()
