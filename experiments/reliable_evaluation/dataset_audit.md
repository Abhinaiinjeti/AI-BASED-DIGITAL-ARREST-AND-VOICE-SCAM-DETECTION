# Dataset Audit Report
**Project:** AI-Based Digital Arrest and Voice Scam Detection Using NLP and Machine Learning  
**Evaluation Directory:** `experiments/reliable_evaluation/`  
**Date:** October 2026  

---

## 1. Executive Summary of Audit Findings
A comprehensive audit of all raw and processed datasets was conducted to inspect class balance, language distributions, duplication, and potential confounding variables.

1. **Total Samples in Merged Repository Corpus:** 4,840 samples
   - Scam (`1`): 3,324 (68.68%)
   - Legitimate (`0`): 1,516 (31.32%)
2. **Identification of Severe Language-Label Confounding in INDICA:**
   - In `indica_indif` (4,097 samples), Telugu is 100% scam (1,342 samples, 0 legitimate), English is 100% scam (1,349 samples, 0 legitimate), and Hindi is 100% legitimate (1,406 samples, 0 scam).
   - This creates an artificial collinearity between language script and the scam label. Any model evaluating this partition learns script tokens rather than semantic fraud logic.
3. **High Template Redundancy in Hinglish Cyber Scam Data:**
   - In `indian_cyber_scam_10k`, the 10,000 raw rows collapse to only 743 unique text messages (9,257 duplicate rows).
   - Out of 743 unique Hinglish calls, 501 samples (67.4%) share cosine similarity >= 0.85 with at least one other sample.
   - Without group-aware splitting, near-identical templates leak into test splits, producing artificial 100% accuracy scores.

---

## 2. Sample Breakdown by Source, Language, and Label

| Source Dataset | Language / Dialect | Legitimate (`0`) | Scam (`1`) | Total Samples | Scam Ratio | Label Reliability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `indian_cyber_scam_10k` | Hinglish | 110 | 633 | 743 | 85.20% | **Reliable Ground Truth** (Manual/Curated) |
| `indica_indif` | English | 0 | 1,349 | 1,349 | 100.00% | **Confounded** (100% Scam, 0% Legit) |
| `indica_indif` | Hindi | 1,406 | 0 | 1,406 | 0.00% | **Confounded** (0% Scam, 100% Legit) |
| `indica_indif` | Telugu | 0 | 1,342 | 1,342 | 100.00% | **Confounded** (100% Scam, 0% Legit) |
| **Total Merged** | — | **1,516** | **3,324** | **4,840** | **68.68%** | — |

---

## 3. Duplication and Leakage Analysis

- **Raw Indian Scam Rows:** 10,000 rows -> 743 unique texts (9,257 exact duplicates).
- **Near-Duplicate Hinglish Samples (Cosine >= 0.85):** 501 / 743 (67.4%)
- **Near-Duplicate Hinglish Samples (Cosine >= 0.90):** 282 / 743 (38.0%)
- **Missing / Null Values:** 0 missing texts, 0 missing labels, 0 invalid labels across the dataset.

---

## 4. Methodological Audit Conclusion
Because the INDICA subsets possess complete collinearity between language and class label (with zero negative controls in English/Telugu and zero positive controls in Hindi), **INDICA cannot serve as defensible ground truth for binary scam classification.**

Therefore, reliable binary model evaluation must focus on the curated, domain-specific Indian Cyber Scam Hinglish corpus ($N=743$) where both classes are present, using **Group-Aware Holdout Splitting** to eliminate template leakage.
