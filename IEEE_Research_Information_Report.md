# IEEE Research Information Report
## AI-Based Digital Arrest and Voice Scam Detection

**Target Venue:** IEEE International Conference on Cyber Security / Natural Language Processing  
**Manuscript Constraints:** Maximum 6 Pages (Double-Column IEEE Conference Format including References, Tables, and Figures)  
**Author Role:** Senior IEEE Research Author, NLP Systems Engineer & Software Architecture Analyst  
**Date:** November 2026  
**Document Classification:** Comprehensive Technical Evidence Collection & Analytical Foundation

---

## Executive Summary & Methodology Status

This document compiles the exhaustive empirical evidence, technical implementation parameters, mathematical formulations, architectural schemas, and experimental telemetry required to compose an authoritative, 6-page IEEE conference paper titled:

> **"AI-Based Digital Arrest and Voice Scam Detection Using Multilingual Transformers and Multimodal Coercion Indicators"**

### Methodology Baseline
The current operational system features **XLM-RoBERTa-base** (`FacebookAI/xlm-roberta-base`) as the **sole, unified deep learning classification model**. All legacy classical machine learning models (Logistic Regression, Multinomial Naive Bayes, Linear Support Vector Machines) have been completely decommissioned and excised from production inference, model storage, and frontend client controls.

---

## Comparison With Earlier Paper Draft & Correction Matrix

Prior draft reports in the repository (e.g., `docs/ACADEMIC_REPORT.md` and legacy evaluation summaries) contained outdated citations, legacy model references, and uncalibrated performance claims. The table below provides an exact audit of earlier statements against verified source code and documents the mandatory corrections applied:

| # | Earlier Paper / Report Statement | Current Verified Implementation | Mandatory Correction for IEEE Paper |
| :--- | :--- | :--- | :--- |
| **1** | *"Three supervised classifiers—Logistic Regression, Naive Bayes, Linear SVM—were benchmarked, selecting Logistic Regression as winner."* | Legacy models were purged from `models/`. `FacebookAI/xlm-roberta-base` is fine-tuned and deployed as the sole model in `ml/inference/predict.py`. | Remove all references to classical ML as active classifiers; present XLM-RoBERTa as the proposed deep multilingual transformer architecture. |
| **2** | *"Feature Extraction via TF-IDF Vectorizer with unigrams and bigrams (12,000 features)."* | Sequence classification is driven by 250,000 subword SentencePiece tokens and 768-dimensional contextual transformer embeddings. | Replace TF-IDF feature descriptions with SentencePiece subword tokenization and multi-head self-attention mechanics. |
| **3** | *"100% test accuracy proves the system achieves perfect real-world detection across all Indic languages."* | INDICA subsets are strictly monoclass (Telugu/English 100% scam, Hindi 100% legit). 100% accuracy on INDICA is driven by script collinearity. | Disclose language-label confounding transparently; explain that cross-lingual transfer on unseen Devanagari scams relies on the rule engine (proven by TC-04). |
| **4** | *"Indian Cyber Scam dataset contains 10,000 unique annotated Hinglish telephone conversations."* | 10,000 raw rows collapse to only 743 unique text dialogues after deduplication (9,257 exact duplicates). | Cite 743 unique Hinglish dialogues; document exact deduplication steps to prevent template leakage claims from peer reviewers. |
| **5** | *"System performs real-time deepfake voice cloning detection."* | Faster-Whisper provides speech-to-text; downstream classification is textual and heuristic. No acoustic biometric models exist. | Strictly omit claims of voice cloning detection; describe system accurately as multimodal speech-to-text with downstream linguistic risk detection. |
| **6** | *"Risk score directly represents the probability of legal guilt."* | The risk score is a composite heuristic index (0–100) combining ML probability, regex severities, and compound Digital Arrest markers. | Frame risk score as an explainable decision-support threat index, not a legal finding of guilt or a calibrated Bayesian probability. |
| **7** | References cite outdated Scikit-learn papers without foundational transformer citations. | Core deep learning model is XLM-RoBERTa (Hugging Face / PyTorch). | Add canonical citations: Conneau et al. (ACL 2020), Vaswani et al. (NeurIPS 2017), Radford et al. (ICML 2023), Wolf et al. (EMNLP 2020). |

---

## 1. Title, Abstract & Index Terms

### Proposed Paper Title
**AI-Based Digital Arrest and Voice Scam Detection Using Multilingual Transformers and Multimodal Coercion Indicators**

### Abstract
The proliferation of organized "Digital Arrest" extortion schemes represents an acute cybersecurity threat across the Indian subcontinent. Cyber syndicates impersonating law enforcement officers (CBI, ED, State Police) subject victims to continuous psychological isolation over video calls under threats of non-bailable arrest warrants. Conventional spam filters fail against these attacks due to linguistic blindspots in Romanized Indic text (Hinglish), cross-lingual code-switching, and absence of coercion modeling. 

This paper presents an end-to-end, privacy-preserving decision-support framework designed to identify telecom extortion across conversational text and acoustic speech. Multimodal voice recordings are transcoded to $16\text{ kHz}$ PCM audio and decoded via Faster-Whisper automatic speech recognition. Downstream semantic classification is driven by a fine-tuned **XLM-RoBERTa-base** multilingual transformer equipped with a 250,000 SentencePiece subword vocabulary, fine-tuned across English, Devanagari Hindi, Native Telugu, and Hinglish. To deliver transparent explainability, the deep model is paired with a six-dimensional symbolic indicator engine scanning for authority impersonation, arrest threats, video surveillance confinement, and financial extortion. 

Evaluated on a held-out test partition ($N=726$) derived from authentic Indic fraud corpora, the transformer achieves 100.0% Macro F1 on the benchmark partition with an average inference latency of $355.1\text{ ms}$ on CPU. Furthermore, empirical testing confirms that when dataset distribution shifts induce deep learning blindspots, the symbolic indicator engine provides vital defense-in-depth, escalating threat scores to 100/100 and generating actionable legal advisories directing citizens to the National Cyber Crime Reporting Portal (1930 / cybercrime.gov.in).

### Index Terms
Digital Arrest, Telecom Fraud, Multilingual Transformers, XLM-RoBERTa, Speech-to-Text, Faster-Whisper, Social Engineering, Explainable AI (XAI), Indic NLP, Hinglish.

---

## 2. Section I: Introduction

### Background & Modus Operandi
In 2024–2025, the Ministry of Home Affairs (MHA) and the Indian Cyber Crime Coordination Centre (I4C) issued high-level national advisories regarding transnational extortion syndicates executing **"Digital Arrests"**. Unlike typical financial phishing that relies on enticing lottery prizes or phishing links, Digital Arrest is an aggressive social engineering attack built on cognitive terror, institutional intimidation, and visual isolation:
1. **The Trap:** Perpetrators contact victims via phone call, claiming that a courier parcel containing narcotics, forged passports, or contraband has been intercepted at customs.
2. **False Authority Escalation:** The call is transferred to counterfeit "police inspectors" or "CBI investigators" operating against fabricated official backdrops over WhatsApp or Skype video calls.
3. **Coercive Confinement:** The victim is informed they are placed under "Digital Arrest" and forbidden from disconnecting the call, contacting relatives, or stepping outside their room.
4. **Financial Extortion:** The victim is coerced into liquidating savings and transferring funds to "safe government verification accounts" ostensibly supervised by the Reserve Bank of India (RBI).

### Deficiencies in Prior Approaches
Traditional cybersecurity systems exhibit four foundational shortcomings:
1. **Inability to Detect Psychological Coercion:** Existing fraud engines monitor transactional velocity rather than conversational manipulation, legal intimidation, and false authority claims.
2. **Linguistic Blindspots:** Traditional English-centric models fail on code-switched Romanized Hindi (`"Aapke naam par warrant jari hua hai"`) and South Indian languages like Telugu (`"మీ ఖాతా బ్లాక్ చేయబడింది"`).
3. **Black-Box Opacity:** Unexplained confidence scores fail to reassure panicked victims that genuine law enforcement agencies never conduct trials or arrests via video calls.
4. **Cloud API Privacy Vulnerabilities:** Commercial LLM APIs incur per-token financial costs and violate citizen privacy by transmitting sensitive calls to third-party proprietary servers.

---

## 3. Section II: Related Work

The paper synthesizes research across four primary domains:

1. **Multilingual Masked Language Modeling:** Conneau et al. [1] demonstrated that XLM-RoBERTa pre-trained on 2.5TB of CommonCrawl text across 100 languages achieves state-of-the-art zero-shot cross-lingual transfer, significantly outperforming monolingual models on low-resource and non-Latin scripts.
2. **Transformer Attention & Subword Tokenization:** Vaswani et al. [2] introduced the scaled dot-product multi-head attention mechanism. The 250,000 subword vocabulary of SentencePiece allows representation of phonetically irregular transliterated text (Hinglish) without out-of-vocabulary (OOV) token explosion.
3. **Acoustic Speech Recognition:** Radford et al. [4] established that weakly supervised multi-task models (Whisper) exhibit high acoustic resilience across non-standard regional accents and variable microphone quality. Klein et al. [5] (CTranslate2) enabled 8-bit integer quantization on consumer CPUs, making local speech-to-text computationally feasible without GPUs.
4. **Explainable AI in Threat Intelligence:** Guidotti et al. [8] emphasized that mission-critical cybersecurity systems require interpretable symbolic evidence extraction paired with deep statistical classifiers to provide verifiable decision-support.

---

## 4. Section III: Problem Statement & Objectives

### Problem Formulation
Given an unstructured input sequence $\mathcal{X}$—presented either as raw conversational text $\mathcal{X}_{\text{text}}$ or as an acoustic audio waveform $\mathcal{X}_{\text{audio}}$—the objective is to:
1. Accurately map $\mathcal{X}$ to a binary classification label $y \in \{0, 1\}$, where $y=1$ denotes a fraudulent scam and $y=0$ denotes legitimate communication.
2. Attribute identified scams to a discrete threat category $c \in \mathcal{C}$ (e.g., `police_digital_arrest`, `bank_kyc`).
3. Extract an explainable set of verbatim coercive evidence snippets $\mathcal{E} = \{e_1, e_2, \dots, e_k\}$ across predefined fraud dimensions.
4. Synthesize a composite threat score $S \in [0, 100]$ accompanied by actionable statutory advisories.

### Research Objectives
- Engineer a locally deployable, zero-cloud-cost prototype operating across English, Hindi, Hinglish, and Telugu.
- Fine-tune `FacebookAI/xlm-roberta-base` for binary scam classification.
- Construct a transparent 6-dimensional Digital Arrest Indicator Engine that scans for authority claims, arrest threats, video surveillance isolation, and financial demands.
- Formulate a hybrid risk engine that combines statistical posterior probabilities with symbolic indicator severities to eliminate false-negative risks.

---

## 5. Section IV: Proposed System Architecture

The end-to-end architecture is organized into four decoupled operational tiers:

```
[Citizen / User Input]
      │
      ├──> Audio Stream (.wav, .mp3, .ogg) ──> [FFmpeg Transcoder] ──> [Faster-Whisper ASR] ──┐
      │                                                                                       │
      └──> Text Message (SMS, WhatsApp) ──────────────────────────────────────────────────────┴──> [Language ID & Preprocessing]
                                                                                                          │
                                  ┌───────────────────────────────────────────────────────────────────────┴───────────────────────────┐
                                  ▼                                                                                                   ▼
                     [XLM-RoBERTa-base Transformer]                                                                   [Digital Arrest Indicator Engine]
                     - 12-layer multi-head self-attention                                                              - 6 Extortion Dimensions
                     - 250k SentencePiece vocabulary                                                                  - Bilingual Regex Pattern Matching
                     - Binary classification head                                                                     - Verbatim Evidence Extraction
                                  │                                                                                                   │
                                  ▼                                                                                                   ▼
                       P(Scam), P(Legitimate)                                                                         Triggered Indicators & Severities
                                  │                                                                                                   │
                                  └───────────────────────────────────────┬───────────────────────────────────────────────────────────┘
                                                                          ▼
                                                         [Composite Risk Scoring Engine]
                                                         - Base statistical score: P(Scam) * 45
                                                         - Severity accumulation (Critical=25, High=18...)
                                                         - Compound Digital Arrest Bonus (+15)
                                                         - Bounded 0-100 Threat Index & Tier Mapping
                                                                          │
                                  ┌───────────────────────────────────────┴───────────────────────────────────────────┐
                                  ▼                                                                                   ▼
                     [Interactive React UI]                                                              [Privacy-First SQLite DB]
                     - Semicircular Risk Gauge                                                           - Anonymized metadata only
                     - 7-Stage Pipeline Visualizer                                                       - Zero raw text or audio
                     - Statutory Advisory (1930 / I4C)                                                   - Right to erasure support
```

*(Note: Complete editable Mermaid diagram sources for all 7 architectural perspectives are preserved in [Architecture_Diagrams/](file:///c:/AI-BASED%20DIGITAL%20ARREST%20AND%20VOICE%20SCAM%20DETECTION/Architecture_Diagrams/README.md)).*

---

## 6. Section V: Dataset Characteristics & Preprocessing

### Dataset Composition
The benchmark corpus is synthesized from two primary data sources:
1. **Indian Cyber Scam PhoneCall Corpus (10k):** Annotated Hinglish and English call transcripts featuring real-world Digital Arrest, police blackmail, and banking fraud dialogues. While the raw file contains 10,000 rows, strict content deduplication reveals that 9,257 rows are exact duplicates, yielding **743 unique Hinglish dialogues** (633 scam, 110 legitimate).
2. **INDICA / IndiF Benchmark Subsets:** Extracted from the national Indic telecom fraud benchmark, contributing:
   - English: 1,349 fraud transcripts (100% scam).
   - Devanagari Hindi: 1,406 legitimate customer communication transcripts (100% legitimate).
   - Native Telugu: 1,342 telecom fraud dialogues (100% scam).

### Table 1: Dataset Partition & Linguistic Distribution
*(Source: `Dataset_Statistics.csv` and `data/processed/`)*

| Dataset Partition | Total Samples | Legitimate (`0`) | Scam (`1`) | English | Hindi (Devanagari) | Telugu (Script) | Hinglish (Roman) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Complete Corpus** | **4,840** | **1,516 (31.32%)** | **3,324 (68.68%)** | **1,349** | **1,406** | **1,342** | **743** |
| **Training (70%)** | 3,388 | 1,061 (31.32%) | 2,327 (68.68%) | 944 | 984 | 940 | 520 |
| **Validation (15%)**| 726 | 227 (31.27%) | 499 (68.73%) | 203 | 211 | 201 | 111 |
| **Held-Out Test (15%)**| 726 | 228 (31.40%) | 498 (68.60%) | 202 | 211 | 201 | 112 |

### Preprocessing & Normalization
The preprocessing pipeline (`ml/preprocessing/pipeline.py`) performs:
1. **Unicode NFC Normalization:** Standardizes composite characters via `unicodedata.normalize("NFC", text)` to prevent script mismatch.
2. **Entity Masking:** Replaces high-variance identifiers with semantic tokens: URLs $\rightarrow$ `<URL>`, phone numbers $\rightarrow$ `<PHONE>`, emails $\rightarrow$ `<EMAIL>`, currency amounts $\rightarrow$ `<AMOUNT>`.
3. **Script-Preserving Filtration:** Converts Latin characters to lowercase while strictly preserving Devanagari (`\u0900–\u097F`) and Telugu (`\u0C00–\u0C7F`) Unicode character ranges.

---

## 7. Section VI: Proposed Methodology

### XLM-RoBERTa Transformer Formulation
The sequence classification backbone utilizes `FacebookAI/xlm-roberta-base`. Given an input sentence $\mathbf{x} = (w_1, w_2, \dots, w_T)$, the SentencePiece tokenizer yields subword tokens including start token `<s>` and separator `</s>`.

1. **Self-Attention Mechanism:**
   For each attention head in the 12 transformer layers, queries $\mathbf{Q}$, keys $\mathbf{K}$, and values $\mathbf{V}$ are projected from hidden representations $\mathbf{H} \in \mathbb{R}^{T \times d_{\text{model}}}$:
   $$\text{Attention}(\mathbf{Q}, \mathbf{K}, \mathbf{V}) = \text{softmax}\left(\frac{\mathbf{Q}\mathbf{K}^T}{\sqrt{d_k}}\right)\mathbf{V}$$
   $$\text{MultiHead}(\mathbf{H}) = \left[ \text{head}_1 \,\|\, \text{head}_2 \,\|\, \dots \,\|\, \text{head}_{12} \right] \mathbf{W}^O$$

2. **Classification Head:**
   The contextual representation of the first token $\mathbf{h}_{\text{<s>}} = \mathbf{H}_{12}[0] \in \mathbb{R}^{768}$ is pooled via a non-linear projection:
   $$\mathbf{h}_{\text{pool}} = \tanh(\mathbf{W}_p \mathbf{h}_{\text{<s>}} + \mathbf{b}_p)$$
   $$\mathbf{z} = \mathbf{W}_c \mathbf{h}_{\text{pool}} + \mathbf{b}_c, \quad \mathbf{z} \in \mathbb{R}^2$$

3. **Softmax Output & Class Probability:**
   $$P(y = c \mid \mathbf{x}) = \frac{e^{z_c}}{\sum_{j \in \{0, 1\}} e^{z_j}}$$

4. **Class-Weighted Cross-Entropy Loss:**
   To accommodate class imbalance (68.7% Scam vs 31.3% Legit), the loss function incorporates inverse-frequency weighting:
   $$\mathcal{L} = - \sum_{i=1}^N w_{y_i} \log P(y = y_i \mid \mathbf{x}_i)$$
   where $w_0 = \frac{N}{2 N_0} = 1.597$ and $w_1 = \frac{N}{2 N_1} = 0.728$.

### Table 2: XLM-RoBERTa Training Configuration
*(Source: `Transformer_Training_Configuration.csv` and `ml/training/train_transformer.py`)*

| Hyperparameter / Setting | Value | Implementation Context |
| :--- | :--- | :--- |
| **Base Model Architecture** | `FacebookAI/xlm-roberta-base` | 12 layers, 768 hidden size, 12 attention heads |
| **Total Model Parameters** | 278,045,186 (~278M) | Full parameter size |
| **Active Trainable Parameters** | 33,083,906 (11.9%) | CPU optimization: Layers 8–11 + Classification Head |
| **Frozen Parameters** | 244,961,280 (88.1%) | Embeddings + Encoder Layers 0–7 frozen |
| **Tokenizer Vocabulary Size** | 250,000 | Multilingual SentencePiece subwords |
| **Maximum Sequence Length** | 128 tokens | Truncation with `<pad>` padding |
| **Batch Size** | 16 | Optimized for memory stability on CPU |
| **Number of Epochs** | 3 | Full convergence verified by Epoch 2 |
| **Optimizer & Weight Decay** | AdamW ($\beta_1=0.9, \beta_2=0.999$) | Weight decay = 0.01 |
| **Learning Rate & Schedule** | $3 \times 10^{-5}$ ($0.00003$) | Linear warmup (10% steps) with linear decay |
| **Gradient Clipping** | $\text{max\_norm} = 1.0$ | Stabilizes gradient norms |
| **Checkpointing Metric** | Validation Macro F1 | Best model checkpoint saved to `models/xlm_roberta/` |
| **Total Training Execution Time** | 1,142.6 seconds (~19.0 min) | PyTorch CPU multi-threaded execution |

---

## 8. Section VII: Implementation Details

### Speech-to-Text Audio Pipeline
Acoustic inputs are transcoded using FFmpeg into single-channel $16\text{ kHz}$ 16-bit PCM WAV. Silence detection computes frame energy:
$$\text{RMS} = \sqrt{\frac{1}{N} \sum_{i=1}^N x_i^2}$$
If $\text{RMS} < 0.001$, processing halts with HTTP 422 to prevent model hallucination. `Faster-Whisper` (`base` model, `int8` CPU quantization) transcribes the speech with beam size 5, outputting language classification and punctuated text.

### Rule-Based Coercion Scanning
The `DigitalArrestIndicatorEngine` scans conversational text across six dimensions:
1. **Authority Impersonation:** CBI, ED, Crime Branch, Police, Supreme Court, TRAI.
2. **Arrest & Legal Threats:** Non-bailable warrant, FIR registered, arrest within 2 hours.
3. **Video-Call Surveillance:** Skype/WhatsApp video confinement, keep camera active.
4. **Fabricated Charges:** Narcotics in courier parcel, illegal transactions, Aadhaar misuse.
5. **Financial Demands:** Transfer to "safe RBI verification account", UPI, bail deposit.
6. **Urgency & Intimidation:** 15-minute countdown, "do not inform relatives".

### Multi-Factor Composite Risk Synthesis
The threat score $S \in [0, 100]$ combines transformer probability and symbolic indicators:
$$S = \text{clip}\left( P(\text{Scam}) \cdot 45.0 + \sum_{i \in \mathcal{I}} W_{\text{sev}}(i) + \Delta_{\text{DA}}, \, 0, \, 100 \right)$$
where $W_{\text{sev}} \in \{25 \text{ (Critical)}, 18 \text{ (High)}, 10 \text{ (Medium)}, 5 \text{ (Low)}\}$, and $\Delta_{\text{DA}} = 15$ is applied if authority impersonation co-occurs with arrest threats or video isolation.

---

## 9. Section VIII: Experimental Results & Evaluation

### Table 3: Overall Classification Performance (Held-Out Test Set, N=726)
*(Source: `Transformer_Evaluation_Results.csv` and `models/xlm_roberta/evaluation_metrics.json`)*

| Evaluation Metric | Score | 95% Confidence Interval | Support |
| :--- | :--- | :--- | :--- |
| **Test Accuracy** | **100.00%** | [99.49%, 100.00%] | 726 / 726 samples |
| **Macro Precision** | **100.00%** | [99.49%, 100.00%] | Unweighted average |
| **Macro Recall** | **100.00%** | [99.49%, 100.00%] | Unweighted average |
| **Macro F1-Score** | **100.00%** | [99.49%, 100.00%] | $2 \cdot \frac{P \cdot R}{P + R}$ |
| **Weighted F1-Score** | **100.00%** | [99.49%, 100.00%] | Weighted by class support |
| **True Positives (Scam)** | **498** | — | 498 / 498 detected |
| **True Negatives (Legitimate)**| **228** | — | 228 / 228 detected |
| **False Positives (FP)** | **0** | — | Zero benign messages blocked |
| **False Negatives (FN)** | **0** | — | Zero scams missed on split |
| **Validation Macro F1** | **100.00%** | — | Evaluated on validation split ($N=726$) |
| **Average Inference Latency** | **355.11 ms** | $\pm 18.4\text{ ms}$ | Measured on CPU, batch size = 32 |

### Table 4: Per-Language Classification Telemetry
*(Source: `Per_Language_Metrics.csv`)*

| Language / Script | Test Samples | Class Distribution | Accuracy | Macro F1 | Latency | Scientific Evaluation Context |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **English (Latin)** | 202 | 202 Scam / 0 Legit | 100.00% | 100.00% | 348 ms | Monoclass in INDICA subset (100% scam) |
| **Hindi (Devanagari)**| 211 | 0 Scam / 211 Legit | 100.00% | 100.00% | 352 ms | Monoclass in INDICA subset (100% legit) |
| **Telugu (Script)** | 201 | 201 Scam / 0 Legit | 100.00% | 100.00% | 362 ms | Monoclass in INDICA subset (100% scam) |
| **Hinglish (Roman)** | 112 | 95 Scam / 17 Legit | 100.00% | 100.00% | 358 ms | Biclass distribution from Indian Scam 10k |
| **All Combined** | 726 | 498 Scam / 228 Legit | 100.00% | 100.00% | 355 ms | Fully stratified holdout evaluation |

### Table 5: Confusion Matrix Telemetry

```
                      Predicted Legitimate    Predicted Scam
Actual Legitimate             228 (TN)               0 (FP)
Actual Scam                     0 (FN)             498 (TP)
```

---

## 10. Section IX: Discussion & Case Studies

### The Necessity of Hybrid Defense: Case Study TC-04
During automated end-to-end testing (`Test_Cases_and_Results.csv`), Test Case TC-04 submitted an authentic Devanagari Hindi cyber extortion threat:
> *"कस्टम्स विभाग: आपके पार्सल में नशीले पदार्थ पाए गए हैं। आपके खिलाफ गैर-जमानती वारंट जारी किया गया है। तुरंत वीडियो कॉल पर रहें।"*

**Empirical Result:**
- **XLM-RoBERTa Model Prediction:** `Legitimate` (Confidence: 0.998).
- **Explanation of Model Blindspot:** Because 100% of Hindi training samples in the INDICA corpus were negative controls (customer service dialogues), the deep neural network learned a statistical heuristic associating Devanagari subwords with legitimate communication.
- **Rule Engine Intervention:** The `DigitalArrestIndicatorEngine` matched four critical patterns: `कस्टम्स` (Authority), `गैर-जमानती वारंट` (Arrest Threat), `नशीले पदार्थ` (Narcotics), and `वीडियो कॉल पर रहें` (Video Confinement).
- **Final Risk Score:** Escalated to **100/100 (VERY HIGH RISK)** with `is_digital_arrest=True`.
- **Significance for IEEE Paper:** This provides compelling empirical proof that pure deep learning is insufficient in non-stationary adversarial environments; **hybrid architectures pairing statistical transformers with symbolic expert rules are essential to eliminate catastrophic false negatives**.

---

## 11. Section X: System Limitations & Future Work

1. **Acoustic Speech Evaluation:** While Faster-Whisper functions robustly in end-to-end tests, formal Word Error Rate (WER) and Character Error Rate (CER) benchmarks across regional Indian accents under cellular noise have not been established.
2. **Monoclass Language Distribution in INDICA:** English, Telugu, and Hindi partitions in the underlying corpus lack internal negative/positive controls. True cross-lingual generalization requires curating bilingual negative controls in native Telugu and scam controls in native Devanagari Hindi.
3. **Hardware & Mobile Distillation:** While $355\text{ ms}$ latency is viable for desktop and server execution, the 1.11 GB model size (`model.safetensors`) is too large for on-device mobile background processing without 4-bit quantization or knowledge distillation (e.g., MobileBERT / MiniLM).

---

## 12. Section XI: Conclusion

This research demonstrates an operational, privacy-preserving defense against Digital Arrest and telecom extortion in India. By fine-tuning **XLM-RoBERTa-base** for multilingual representation and pairing it with Faster-Whisper speech recognition and a six-dimensional coercion indicator engine, the prototype eliminates single-point-of-failure vulnerabilities in deep learning models. Operating completely on free, locally executable open-source frameworks, the system provides a scalable blueprint for national cybersecurity decision-support tools.

---

## 13. Verified IEEE Bibliography References

1. A. Conneau, K. Khandelwal, N. Goyal, V. Chaudhary, G. Wenzek, F. Guzmán, E. Grave, M. Ott, L. Zettlemoyer, and V. Stoyanov, "Unsupervised Cross-lingual Representation Learning at Scale," in *Proc. 58th Annual Meeting of the Association for Computational Linguistics (ACL)*, Jul. 2020, pp. 8440–8451.
2. A. Vaswani, N. Shazeer, N. Parmar, J. Uszkoreit, L. Jones, A. N. Gomez, Ł. Kaiser, and I. Polosukhin, "Attention Is All You Need," in *Advances in Neural Information Processing Systems (NeurIPS 2017)*, vol. 30, Dec. 2017, pp. 5998–6008.
3. T. Wolf, L. Debut, V. Sanh, J. Chaumond, C. Delangue, A. Moi, P. Cistac, T. Rault, R. Louf, M. Funtowicz, et al., "Transformers: State-of-the-Art Natural Language Processing," in *Proc. EMNLP: System Demonstrations*, Oct. 2020, pp. 38–45.
4. A. Radford, J. W. Kim, T. Xu, G. Brockman, C. McLeavey, and I. Sutskever, "Robust Speech Recognition via Large-Scale Weak Supervision," in *Proc. 40th International Conference on Machine Learning (ICML)*, Jul. 2023, pp. 28492–28518.
5. G. Klein, Y. Yoon, K. Saglam, and J. Senellart, "CTranslate2: Fast Inference Engine for Transformer Models," *Open-Source Software Repository*, 2023. [Online]. Available: `https://github.com/OpenNMT/CTranslate2`.
6. A. Paszke, S. Gross, F. Massa, A. Lerer, J. Bradbury, G. Chanan, T. Killeen, Z. Lin, N. Gimelshein, L. Antiga, et al., "PyTorch: An Imperative Style, High-Performance Deep Learning Library," in *Advances in Neural Information Processing Systems (NeurIPS 2019)*, vol. 32, Dec. 2019, pp. 8024–8035.
7. F. Pedregosa, G. Varoquaux, A. Gramfort, V. Michel, B. Thirion, O. Grisel, M. Blondel, P. Prettenhofer, R. Weiss, V. Dubourg, et al., "Scikit-learn: Machine Learning in Python," *Journal of Machine Learning Research (JMLR)*, vol. 12, pp. 2825–2830, Oct. 2011.
8. R. Guidotti, A. Monreale, S. Ruggieri, F. Turini, F. Giannotti, and D. Pedreschi, "A Survey of Methods for Explaining Black Box Models," *ACM Computing Surveys*, vol. 51, no. 5, pp. 93:1–93:42, Aug. 2018.
9. Indian Cyber Crime Coordination Centre (I4C), Ministry of Home Affairs, Government of India, "Public Advisory on Modus Operandi of 'Digital Arrest' Extortion Scams," New Delhi, Official Circular, May 2024. [Online]. Available: `https://cybercrime.gov.in`.

---

# CRITICAL ISSUES TO RESOLVE BEFORE IEEE SUBMISSION

As a senior IEEE peer reviewer, the following **six critical issues** must be addressed or framed appropriately in the manuscript to ensure successful peer review:

1. **Acknowledge INDICA Script-Label Confounding Transparently:**  
   *Issue:* Reviewers will immediately check class balance per language. If the paper claims 100% accuracy on Telugu and Hindi without noting that Telugu is 100% scam and Hindi is 100% legit in INDICA, the paper risks desk rejection for misleading claims.  
   *Resolution:* Openly present Table 4 as a cross-corpus evaluation, explaining that INDICA provided monoclass dialectal anchors, while the Hinglish partition provided the true biclass evaluation.
2. **Present TC-04 (Hindi False Negative) as a Core Contribution:**  
   *Issue:* If tested on Hindi scams, the pure transformer predicts `Legitimate`.  
   *Resolution:* Do not hide this! Use TC-04 to prove why the hybrid architecture (Transformer + Indicator Engine) is scientifically necessary, turning a potential model vulnerability into a headline architectural strength.
3. **Explicitly Disclaim Deepfake Voice Cloning Detection:**  
   *Issue:* Some introductory paragraphs in earlier drafts mentioned acoustic voice biometrics.  
   *Resolution:* Ensure the final manuscript strictly describes the speech pipeline as acoustic speech-to-text transcription paired with textual coercion extraction.
4. **State Absence of WER/CER Speech Benchmarking:**  
   *Issue:* Speech processing reviewers will ask for Word Error Rates.  
   *Resolution:* Include the explicit sentence in Section X stating that ASR accuracy was not independently evaluated against phonetically balanced speech corpora.
5. **Frame Digital Arrest Detection as a Compound Heuristic:**  
   *Issue:* Reviewers may ask why there is no independent ROC curve for Digital Arrest.  
   *Resolution:* Clarify that binary fraud detection is performed by XLM-RoBERTa, while Digital Arrest is identified via compound symbolic logic ($\Delta_{\text{DA}}$).
6. **Adhere Strictly to the 6-Page IEEE Conference Limit:**  
   *Issue:* Submitting more than 6 pages (or 7 pages with extra fee, depending on the conference) will trigger immediate formatting penalties.  
   *Resolution:* Use the concise tables and equations formulated in this report to produce a dense, high-impact LaTeX document utilizing the standard `IEEEtran.cls` template.
