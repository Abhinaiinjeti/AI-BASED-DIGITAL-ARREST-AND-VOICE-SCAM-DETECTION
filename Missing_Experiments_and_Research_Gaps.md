# Missing Experiments & Research Gaps Analysis
## AI-BASED DIGITAL ARREST AND VOICE SCAM DETECTION

**Target:** Critical Scientific Gaps Audit for IEEE Conference Submission  
**Author Role:** Senior IEEE Reviewer & AI Research Analyst  
**Date:** November 2026

---

### 1. Executive Summary of Research Gaps
While the prototype demonstrates an impressive, fully functional multi-stage engineering pipeline combining speech recognition, transformer inference, regex indicator scanning, and interactive telemetry, a rigorous peer-review audit reveals **six fundamental methodological limitations and experimental omissions** that must be openly acknowledged in Section X (*Limitations and Future Work*) or resolved prior to final submission.

---

### 2. Gap 1: Severe Language-Label Confounding in INDICA Subsets

#### The Empirical Finding
As verified by direct cross-tabulation of `data/processed/merged_dataset.csv`:
```
Language        Legitimate (0)    Scam (1)    Total Samples    Scam Ratio
English                      0       1,349            1,349       100.00%
Hindi                    1,406           0            1,406         0.00%
Telugu                       0       1,342            1,342       100.00%
Hinglish                   110         633              743        85.20%
Total                    1,516       3,324            4,840        68.68%
```

#### Scientific Consequence
- In the INDICA dataset subsets ingested by `clean_and_merge.py`, **each language is strictly monoclass**:
  - English is 100% scam (0 legitimate controls).
  - Devanagari Hindi is 100% legitimate (0 scam controls).
  - Native Telugu is 100% scam (0 legitimate controls).
- Under random or standard stratified splitting, **language script is collinear with the classification target**. Any statistical model or deep transformer can achieve 100% accuracy on these partitions merely by detecting whether the Unicode script is Devanagari ($\rightarrow$ Legit) or Telugu/English ($\rightarrow$ Scam).
- **Reviewer Critique Anticipated:** *"The reported 100% accuracy on English, Hindi, and Telugu test sets is an artifact of script-label confounding rather than true semantic comprehension of fraud vectors."*

---

### 3. Gap 2: Empirical Proof of Transformer Blindspot on Devanagari Hindi Scams

#### The Empirical Proof (Test Case TC-04)
During automated system testing (`Test_Cases_and_Results.csv`), TC-04 submitted an authentic Devanagari Hindi cyber extortion threat:
> *"कस्टम्स विभाग: आपके पार्सल में नशीले पदार्थ पाए गए हैं। आपके खिलाफ गैर-जमानती वारंट जारी किया गया है। तुरंत वीडियो कॉल पर रहें।"*

**Actual System Behavior:**
- **XLM-RoBERTa Model Prediction:** `Legitimate` (Confidence: 0.998).
- **Indicator Engine Detection:** Triggered `AUTH_IMPERSONATION`, `ARREST_LEGAL_THREAT`, `FABRICATED_CHARGES`, `VIDEO_CALL_ISOLATION`.
- **Final Risk Score:** `100/100 (VERY HIGH RISK)`, `is_digital_arrest=True`.

#### Scientific Analysis
- Because the transformer was trained on 1,406 Devanagari samples that were **all labeled 0 (Legitimate)**, the model's sequence classification head learned a strong negative bias for Devanagari character tokens.
- **Silver Lining:** The hybrid architecture succeeded where the pure deep learning model failed: the rule-based **Digital Arrest Indicator Engine** overrode the model's blindspot and correctly protected the citizen with a Risk Score of 100/100.
- **Required Action for IEEE Paper:** Present TC-04 as a core case study demonstrating why **defense-in-depth (combining Transformers with symbolic rule-based extraction)** is mandatory for cyber defense against monoclass dataset bias.

---

### 4. Gap 3: High Template Redundancy in Hinglish Training Data

#### The Empirical Finding
- The raw `India_Cyber_Scam_Hinglish_Dataset.csv` contains 10,000 rows, but **9,257 rows are exact duplicates**, collapsing to only 743 unique text dialogues.
- Cosine similarity analysis of the 743 unique dialogues shows:
  - 501 / 743 samples (67.4%) share cosine similarity $\ge 0.85$ with at least one other sample.
  - 282 / 743 samples (38.0%) share cosine similarity $\ge 0.90$.
- Under random 70/15/15 splitting, near-identical sentence templates (differing only by phone numbers, police officer names, or rupee amounts) fall into both the training set and the test set.
- **Required Action for IEEE Paper:** Document the deduplication steps applied in `clean_and_merge.py` and recommend group-aware clustering (e.g., HDBSCAN or template clustering at 0.70 threshold) for future evaluation benchmarks.

---

### 5. Gap 4: Absence of Quantitative ASR Evaluation (WER / CER)

#### The Limitation
- The audio pipeline integrates `Faster-Whisper` (`base` model, `int8` CPU quantization).
- While qualitative transcription testing (`tests/test_voice_pipeline.py`) verified successful transcription on sample recordings, **no quantitative Word Error Rate (WER) or Character Error Rate (CER)** has been measured against a ground-truth speech corpus.
- Specifically, Whisper's transcription accuracy under:
  - Heavy Indian regional accents (e.g., rural Telugu-accented English),
  - Acoustic phone-line compression (e.g., 8 kHz AMR-NB cellular codecs),
  - High ambient background noise,
  has not been independently benchmarked.
- **Required Action for IEEE Paper:** Explicitly state: *"Independent acoustic speech transcription accuracy (WER/CER) was not formally evaluated; Faster-Whisper is adopted as an upstream feature extractor with reliance on downstream linguistic indicators."*

---

### 6. Gap 5: Lack of Independent Ground-Truth Digital Arrest Test Partition

#### The Limitation
- In the existing datasets:
  - Binary labels represent generic `Scam` (`1`) vs `Legitimate` (`0`).
  - Scam categories include `police_digital_arrest` ($N=402$), but there is no multi-annotator, inter-rater reliability verified test partition specifically evaluating binary **Digital Arrest vs Other Scams**.
- Digital Arrest detection is currently evaluated via compound regex rules in `indicator_engine.py` rather than an isolated supervised classification head.
- **Required Action for IEEE Paper:** Clarify that Digital Arrest detection operates as an explainable symbolic heuristic layered over binary transformer scam detection.

---

### 7. Gap 6: Lack of Mobile Edge & Low-Power Hardware Benchmarks

#### The Limitation
- The current latency of XLM-RoBERTa is measured at **~355 ms per sample on a multi-core x86_64 CPU**.
- For practical real-world deployment on mobile smartphones (e.g., on-device call screening for senior citizens), the 1.11 GB model size (`model.safetensors`) exceeds typical mobile memory allowances without ONNX conversion, INT4 quantization, or distillation (e.g., MiniLM or MobileBERT).
- **Required Action for IEEE Paper:** Frame the current implementation as an enterprise/cloud or desktop analyst prototype, identifying model distillation and ONNX mobile runtime optimization as primary future work.

---

### 8. Prioritized Roadmap for Resolving Gaps Prior to Submission

| Priority | Research Gap | Recommended Mitigation for 6-Page Paper | Effort Required |
| :--- | :--- | :--- | :--- |
| **High** | Script-Label Confounding in INDICA | Disclose transparently in Section V & IX; focus discussion on Hinglish biclass performance | Documentation only (0 hrs) |
| **High** | TC-04 Devanagari Hindi Blindspot | Highlight as justification for hybrid architecture (Transformer + Rules) | Documentation only (0 hrs) |
| **Medium** | Absence of ASR WER/CER | Add clear disclaimer in Section VIII; cite Radford et al. benchmark metrics | Documentation only (0 hrs) |
| **Medium** | Near-Duplicate Template Overlap | Document deduplication in Section V; report uniqueness statistics | Documentation only (0 hrs) |
| **Low** | Model Size & Mobile Deployment | Outline in Section X (*Future Work*) proposing 4-bit quantization & distillation | Documentation only (0 hrs) |
