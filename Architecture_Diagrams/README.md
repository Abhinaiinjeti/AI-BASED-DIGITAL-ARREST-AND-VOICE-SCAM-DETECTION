# Architecture Diagrams Specification
## AI-BASED DIGITAL ARREST AND VOICE SCAM DETECTION

This directory contains the 7 official architecture and design diagrams for the IEEE conference paper, generated directly from verified project source code.

---

### 1. Overall System Architecture
```mermaid
graph TB
    subgraph Client_Layer ["Client Presentation Layer (React 19 + Vite)"]
        UI_Home["Home & Live Status View"]
        UI_Text["Text Analysis Studio"]
        UI_Voice["Voice Analysis Studio (Web Audio API Recorder)"]
        UI_Dash["Telemetry & Real-Time Dashboard (Recharts)"]
        UI_History["Audit History View"]
        UI_About["Academic Report & Specifications"]
    end

    subgraph API_Gateway ["FastAPI Application Gateway (Uvicorn Async ASGI)"]
        Router["APIRouter (/api)"]
        Route_Health["GET /api/health"]
        Route_Models["GET /api/models/info"]
        Route_Text["POST /api/analyze/text"]
        Route_Audio["POST /api/analyze/audio"]
        Route_History["GET / DELETE /api/history"]
        Route_Stats["GET /api/stats"]
    end

    subgraph Audio_Subsystem ["Audio Ingestion & ASR Engine"]
        FFmpeg_Val["Audio Validator & FFmpeg Transcoder (16kHz Mono PCM WAV)"]
        RMS_Energy["RMS Energy Silence Detector (Threshold = 0.001)"]
        Whisper_ASR["Faster-Whisper Engine (base, CPU int8, ASR)"]
    end

    subgraph NLP_Linguistic ["NLP & Linguistic Preprocessing"]
        Lang_ID["Script & Phonetic Language Identifier (English, Hindi, Telugu, Hinglish)"]
        Text_Clean["Domain-Preserving Preprocessor (NFC, Entity Masking, Script Retention)"]
    end

    subgraph ML_Inference ["Transformer & Category Inference Engine"]
        XLM_Tok["XLM-RoBERTa Tokenizer (SentencePiece, Max Len=128)"]
        XLM_Model["Fine-Tuned XLM-RoBERTa-base (PyTorch CPU, 12 Layers)"]
        Cat_Classifier["Multiclass Category Classifier (Linear Support Vector Model)"]
    end

    subgraph Decision_Support ["Explainable Risk & Decision Support Engine"]
        Rule_Engine["Digital Arrest Indicator Engine (6 Extortion Dimensions)"]
        Risk_Engine["Multi-Factor Risk Scoring Engine (0-100 Score, Tiers, Penalties)"]
        Advisory["Contextual Legal Advisory (1930 / cybercrime.gov.in)"]
    end

    subgraph Storage_Layer ["Persistent Storage Layer"]
        DB[(Local SQLite Database: scam_detection.db)]
        Model_Files["Model Weights: models/xlm_roberta/model.safetensors (1.11 GB)"]
    end

    UI_Text --> Route_Text
    UI_Voice --> Route_Audio
    UI_Dash --> Route_Stats
    UI_History --> Route_History

    Route_Audio --> FFmpeg_Val
    FFmpeg_Val --> RMS_Energy
    RMS_Energy --> Whisper_ASR
    Whisper_ASR --> Text_Clean

    Route_Text --> Lang_ID
    Route_Text --> Text_Clean

    Text_Clean --> XLM_Tok
    XLM_Tok --> XLM_Model
    Text_Clean --> Cat_Classifier
    Text_Clean --> Rule_Engine

    XLM_Model --> Risk_Engine
    Cat_Classifier --> Risk_Engine
    Rule_Engine --> Risk_Engine
    Risk_Engine --> Advisory
    Advisory --> DB
    XLM_Model -.-> Model_Files

```

---

### 2. Level 0 Data Flow Diagram (Context Diagram)
```mermaid
flowchart TD
    Citizen([User / Citizen / Analyst])
    System((AI-Based Digital Arrest & Voice Scam Detection System))
    LawEnforcement([National Cyber Crime Reporting Portal / I4C - 1930])

    Citizen -- "Submits suspicious message text or call recording (WAV/MP3/OGG)" --> System
    System -- "Returns Threat Level, Risk Score (0-100), Identified Indicators, Verbatim Quotes" --> Citizen
    System -- "Provides formatted Incident Advisory directing to reporting hotline" --> Citizen
    Citizen -- "Files verified fraud complaint with evidence" --> LawEnforcement

```

---

### 3. Level 1 Data Flow Diagram (Functional DFD)
```mermaid
flowchart TD
    User([User / Citizen])
    
    subgraph P1 ["Process 1: Ingestion & Validation"]
        P1_1["1.1 Receive Text / Audio"]
        P1_2["1.2 Format & Size Validation"]
    end

    subgraph P2 ["Process 2: Acoustic Speech Recognition"]
        P2_1["2.1 FFmpeg Normalization (16kHz PCM)"]
        P2_2["2.2 RMS Energy Silence Check"]
        P2_3["2.3 Faster-Whisper ASR Transcription"]
    end

    subgraph P3 ["Process 3: Linguistic Analysis & Preprocessing"]
        P3_1["3.1 Script & Language Detection"]
        P3_2["3.2 Domain-Preserving Token Cleaning"]
    end

    subgraph P4 ["Process 4: Transformer Deep Classification"]
        P4_1["4.1 Subword Tokenization"]
        P4_2["4.2 XLM-RoBERTa Forward Pass"]
        P4_3["4.3 Multiclass Category Classification"]
    end

    subgraph P5 ["Process 5: Indicator & Coercion Scanning"]
        P5_1["5.1 Regex Indicator Matcher (6 Dimensions)"]
        P5_2["5.2 Verbatim Evidence Extraction"]
    end

    subgraph P6 ["Process 6: Composite Risk Synthesis & Advisory"]
        P6_1["6.1 Base ML Score Computation"]
        P6_2["6.2 Severity Weighting & Compound DA Bonus"]
        P6_3["6.3 Tier Mapping & Legal Advisory Generation"]
    end

    subgraph D1 ["Data Store"]
        DB[(SQLite: analysis_history)]
    end

    User --> P1_1
    P1_1 --> P1_2
    P1_2 -- "Audio" --> P2_1
    P1_2 -- "Text" --> P3_1

    P2_1 --> P2_2
    P2_2 --> P2_3
    P2_3 --> P3_1

    P3_1 --> P3_2
    P3_2 --> P4_1
    P3_2 --> P5_1

    P4_1 --> P4_2
    P4_2 --> P4_3
    P4_3 --> P6_1

    P5_1 --> P5_2
    P5_2 --> P6_2

    P6_1 --> P6_2
    P6_2 --> P6_3
    P6_3 --> DB
    P6_3 --> User

```

---

### 4. Use Case Diagram
```mermaid
graph LR
    User((Citizen / Target Victim))
    Analyst((Cybersecurity Analyst))

    subgraph System_Boundary ["AI-Based Digital Arrest & Voice Scam Detection Platform"]
        UC1["UC-1: Analyze Suspicious Text Message"]
        UC2["UC-2: Upload Audio / Call Recording"]
        UC3["UC-3: Record Live Audio via Web Microphone"]
        UC4["UC-4: Inspect Multi-Stage Visual Pipeline"]
        UC5["UC-5: Review Threat Indicators & Quotes"]
        UC6["UC-6: Access Emergency Guidance (1930)"]
        UC7["UC-7: Export Analysis Report (JSON)"]
        UC8["UC-8: Query Real-Time Telemetry Dashboard"]
        UC9["UC-9: View Session Audit History"]
        UC10["UC-10: Purge Local Session History"]
        UC11["UC-11: Review Model Benchmark Telemetry"]
    end

    User --> UC1
    User --> UC2
    User --> UC3
    User --> UC4
    User --> UC5
    User --> UC6
    User --> UC7

    Analyst --> UC1
    Analyst --> UC2
    Analyst --> UC5
    Analyst --> UC8
    Analyst --> UC9
    Analyst --> UC10
    Analyst --> UC11

```

---

### 5. Sequence Diagram (End-to-End Analysis Workflow)
```mermaid
sequenceDiagram
    autonumber
    actor User as User / Citizen
    participant UI as React Frontend
    participant API as FastAPI Backend
    participant Audio as AudioService (FFmpeg + Whisper)
    participant NLP as TextPreprocessor
    participant Model as XLM-RoBERTa (Predictor)
    participant Ind as IndicatorEngine
    participant Risk as RiskEngine
    participant DB as SQLite Database

    User->>UI: Submit Message / Call Audio
    UI->>API: POST /api/analyze/text (or /analyze/audio)
    
    opt Audio Input
        API->>Audio: validate_audio_file(file)
        Audio->>Audio: FFmpeg convert to 16kHz PCM WAV
        Audio->>Audio: check_audio_energy(RMS)
        Audio->>Audio: WhisperModel.transcribe()
        Audio-->>API: {transcript, duration, language}
    end

    API->>NLP: clean_text(raw_text)
    NLP-->>API: cleaned_text
    
    par Dual Inference & Rule Scanning
        API->>Model: predict(cleaned_text)
        Model->>Model: SentencePiece tokenize(max_len=128)
        Model->>Model: Forward pass through 12-layer Transformer
        Model->>Model: Softmax probabilities + Category predict
        Model-->>API: {label, confidence, scam_probability, scam_category, latency_ms}
    and Rule Scanning
        API->>Ind: scan_indicators(raw_text)
        Ind->>Ind: Regex matching across 6 dimensions
        Ind->>Ind: Extract verbatim quotes & assign severity
        Ind-->>API: [IndicatorItem, ...]
    end

    API->>Risk: calculate_risk(ml_pred, indicators)
    Risk->>Risk: S_raw = P_scam * 45 + Sum(W_sev) + Delta_DA
    Risk->>Risk: Map to Tier (LOW, SUSPICIOUS, HIGH, VERY HIGH)
    Risk->>Risk: Generate official legal advisory
    Risk-->>API: {risk_score, risk_level, is_digital_arrest, recommendation}

    API->>DB: record_analysis(metadata, privacy-first)
    DB-->>API: record_id

    API->>UI: AnalysisResponse JSON (Risk, Indicators, Pipeline Stages)
    UI->>User: Render Risk Gauge, Pipeline Animation, Advisory

```

---

### 6. Software Class Diagram
```mermaid
classDiagram
    class ScamPredictor {
        -tokenizer: AutoTokenizer
        -model: AutoModelForSequenceClassification
        -category_classifier: LogisticRegression
        -vectorizer: TfidfVectorizer
        -label_encoder: LabelEncoder
        -device: torch.device
        +__init__()
        -_load_artifacts()
        +predict(raw_text: str) dict
        -_predict_category(cleaned_text: str) str
    }

    class TextPreprocessor {
        +PRESERVED_TOKENS: set
        +URL_PATTERN: Pattern
        +PHONE_PATTERN: Pattern
        +AMOUNT_PATTERN: Pattern
        +clean_text(text: str) str
        +transform(texts: list) list
    }

    class AudioService {
        +ALLOWED_EXTENSIONS: set
        +MAX_FILE_SIZE_BYTES: int
        +MAX_DURATION_SECONDS: int
        +model_size: str
        -_get_whisper_model() WhisperModel
        +validate_audio_file(file_path: Path) dict
        +transcribe(audio_path: Path, language: str) dict
    }

    class DigitalArrestIndicatorEngine {
        -rules: list
        -_compile_rules() list
        +scan_indicators(text: str) list
    }

    class RiskEngine {
        +SEVERITY_WEIGHTS: dict
        +ML_BASE_WEIGHT: float
        +calculate_risk(ml_pred: dict, indicators: list) dict
        -_generate_recommendation(risk_level: str, is_da: bool, ids: set) str
    }

    class LanguageService {
        +TELUGU_RANGE: Pattern
        +DEVANAGARI_RANGE: Pattern
        +HINGLISH_WORDS: set
        +detect_language(text: str) dict
    }

    ScamPredictor --> TextPreprocessor
    RiskEngine ..> ScamPredictor : consumes ml_pred
    RiskEngine ..> DigitalArrestIndicatorEngine : consumes indicators

```

---

### 7. Entity Relationship (ER) Diagram
```mermaid
erDiagram
    ANALYSIS_HISTORY {
        int id PK "Auto-increment primary key"
        text timestamp "ISO 8601 execution timestamp"
        text input_type "'text' or 'voice'"
        text detected_language "English, Hindi, Telugu, Hinglish, uncertain"
        text classification "'Scam' or 'Legitimate'"
        text scam_category "police_digital_arrest, bank_kyc, etc."
        text risk_level "'LOW', 'SUSPICIOUS', 'HIGH', 'VERY HIGH'"
        int risk_score "Integer bounded 0 to 100"
        real model_confidence "Transformer softmax probability 0.0-1.0"
        int indicator_count "Count of coercive indicators triggered"
        int is_digital_arrest "Binary flag 0 or 1"
        real duration_seconds "Audio length if voice input"
    }

    DEMO_PRESETS {
        text id PK "Preset identifier"
        text title "Descriptive scenario name"
        text category "Scam category ground truth"
        text language "Target linguistic script"
        text expected_risk "Expected risk tier"
        text description "Contextual threat scenario"
        text text "Verbatim test message"
    }

```
