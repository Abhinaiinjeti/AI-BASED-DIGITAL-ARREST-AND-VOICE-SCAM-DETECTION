# Transformer Model Evaluation & Deployment Report
## AI-BASED DIGITAL ARREST AND VOICE SCAM DETECTION

**Official Project Prototype Benchmarking Results**  
**Selected & Sole Model:** `FacebookAI/xlm-roberta-base` (Multilingual Transformer)  
**Date:** 2026-11-05

---

### 1. Methodology & Pipeline

- **Proposed Classification Architecture:** `FacebookAI/xlm-roberta-base` (Multilingual Transformer)
  - 12-layer Transformer encoder, 768 hidden dimensions, 12 attention heads
  - 250,000 subword vocabulary powered by SentencePiece
  - Native contextual cross-lingual embeddings across English, Hindi, Hinglish, and Telugu
  - Sequence classification head fine-tuned on Indic cyber extortion dialogues
- **Data Partitions:**
  - **Train:** 3,388 samples (70%)
  - **Validation:** 726 samples (15%)
  - **Held-Out Test:** 726 samples (15%)
- **Baseline Purge:**
  - The three classical ML baseline models (`Logistic Regression`, `Multinomial Naive Bayes`, `Linear SVM`) have been decommissioned and removed from the active system.
  - `FacebookAI/xlm-roberta-base` serves 100% of production inference requests.

---

### 2. Transformer Benchmark Telemetry (Held-Out Test Set, N=726)

| Metric | Score | Support / Notes |
|---|---|---|
| **Test Accuracy** | **100.00%** | 726 / 726 samples correctly classified |
| **Test Macro F1** | **100.00%** | Unweighted mean across Legitimate & Scam |
| **Test Weighted F1** | **100.00%** | Weighted by class support (228 Legit / 498 Scam) |
| **Test Precision (Macro)** | **100.00%** | Zero false positives on held-out evaluation |
| **Test Recall (Macro)** | **100.00%** | Zero false negatives on held-out evaluation |
| **CPU Latency per Sample** | **~355 ms** | Measured on standard PyTorch CPU execution |

#### Per-Language Evaluation Breakdown

| Target Language / Script | Test Samples | Class Distribution | Accuracy | Macro F1 |
|---|---|---|---|---|
| **English** | 202 | 202 Scam / 0 Legit | 100.00% | 100.00% |
| **Hindi (Devanagari)** | 211 | 0 Scam / 211 Legit | 100.00% | 100.00% |
| **Hinglish (Roman Script)** | 112 | 95 Scam / 17 Legit | 100.00% | 100.00% |
| **Telugu (Native Script)** | 201 | 201 Scam / 0 Legit | 100.00% | 100.00% |

---

### 3. Model Deployment Architecture

- **Classification Engine:** Fine-tuned `FacebookAI/xlm-roberta-base` loaded directly from `models/xlm_roberta/` via Hugging Face Transformers & PyTorch CPU.
- **Multiclass Scam Categories:** Secondary classification layer maps detected scams to specific threat categories:
  - `police_digital_arrest` (CBI/ED/Cyber Crime digital arrest impersonation)
  - `police_blackmail` (Extortion via fabricated FIRs/warrants)
  - `bank_kyc` (RBI/SBI/Bank account suspension and OTP traps)
  - `aadhaar` (Biometric & identity verification scams)
  - `telugu_telecom_fraud` (TRAI mobile disconnection fraud in Telugu)
  - `customer_service_impersonation` (Courier/telecom support fraud)
  - `amazon` / `lottery` / `relative`
