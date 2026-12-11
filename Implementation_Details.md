# Implementation Details & Software Engineering Specifications
## AI-BASED DIGITAL ARREST AND VOICE SCAM DETECTION

**Document Purpose:** Comprehensive software engineering and implementation reference for IEEE Research Paper preparation.  
**Source Code Baseline:** Verified repository state as of November 2026.

---

### 1. Technology Stack & Component Inventory

| Component | Technology | Version | Purpose | Implementation Status |
| :--- | :--- | :--- | :--- | :--- |
| **Programming Language** | Python (CPython) | 3.12.10 (64-bit AMD64) | Core backend, ML training, and inference runtime | **Fully Implemented** |
| **Deep Learning Framework** | PyTorch | 2.15.0+cpu | Transformer execution, tensor manipulation, autograd | **Fully Implemented** |
| **Transformer Library** | Hugging Face Transformers | 5.22.1 | Pretrained model loading, tokenization, pipeline head | **Fully Implemented** |
| **Pretrained Checkpoint** | XLM-RoBERTa-base | FacebookAI/xlm-roberta-base | Multilingual subword contextual sequence representation | **Fully Implemented** |
| **Tokenization Engine** | SentencePiece | 0.2.3 | 250k multilingual subword vocabulary tokenization | **Fully Implemented** |
| **Classical ML / Evaluation** | Scikit-learn | 1.9.0 | Stratified splitting, metrics calculation, category model | **Fully Implemented** |
| **Data Processing** | Pandas / NumPy | 2.3.3 / 2.4.6 | Tabular data manipulation, CSV ingestion, array math | **Fully Implemented** |
| **Model Serialization** | Joblib / Safetensors | 1.5.3 / 0.5.2 | High-speed serialization of models, encoders, and weights | **Fully Implemented** |
| **Speech-to-Text (ASR)** | Faster-Whisper | 1.2.1 | CTranslate2-accelerated local transcription engine | **Fully Implemented** |
| **ASR Backend Engine** | CTranslate2 | 4.5.0 | INT8 quantized inference engine for Faster-Whisper | **Fully Implemented** |
| **Acoustic Transcoding** | FFmpeg (imageio-ffmpeg) | Bundled / System | Normalization to 16 kHz Mono 16-bit PCM WAV | **Fully Implemented** |
| **Web API Backend** | FastAPI | 0.141.1 | High-concurrency async REST API framework | **Fully Implemented** |
| **ASGI Web Server** | Uvicorn | 0.53.0 | Production-grade ASGI HTTP server | **Fully Implemented** |
| **Data Validation** | Pydantic | 2.13.5 | Strict schema validation for HTTP requests and responses | **Fully Implemented** |
| **Database Engine** | SQLite3 | 3.45.1 | Privacy-first persistent audit logging and statistics | **Fully Implemented** |
| **Frontend Framework** | React | 19.2.8 | Single Page Application (SPA) reactive user interface | **Fully Implemented** |
| **Build & Bundler Tool** | Vite | 8.3.1 | Next-generation ESM development server and bundler | **Fully Implemented** |
| **Styling Framework** | Tailwind CSS | 4.3.3 | Utility-first cybersecurity-themed design system | **Fully Implemented** |
| **Iconography** | Lucide React | 1.48.0 | Vector interface icons across pipeline and diagnostic views | **Fully Implemented** |
| **Data Visualization** | Recharts | 3.10.1 | Dynamic telemetry bar charts and pie charts in dashboard | **Fully Implemented** |
| **UI Motion / Transitions** | Framer Motion | 13.4.4 | Smooth stage transitions and animated risk gauge rendering | **Fully Implemented** |
| **Linter / Formatter** | Oxlint | 1.81.0 | High-speed frontend JavaScript/JSX static code linter | **Fully Implemented** |
| **Acoustic Deepfake Detection** | Synthetic Audio Biometrics | N/A | Detecting AI-generated or cloned voice prints | *Planned Future Work (Not Implemented)* |
| **Mobile Native Application** | React Native / Flutter | N/A | On-device cellular telephony call screening | *Planned Future Work (Not Implemented)* |
| **Classical ML Baselines** | Naive Bayes, Logistic Regression, SVM | N/A | Legacy baseline models removed in favor of XLM-RoBERTa | *Decommissioned / Removed* |

---

### 2. Frontend Architecture & User Interface Design

#### Architectural Overview
The user interface is engineered as a modern, reactive Single Page Application (SPA) rooted in `frontend/src/`. It features a unified dark canvas palette (`#080C14`), glassmorphism panel styling with translucent slate borders (`border-slate-800`), and cyan-accented telemetry indicators.

#### Core Page Modules
1. **Home (`Home.jsx`):** System landing overview, live backend health badge (`/api/health`), interactive feature highlights, and architecture synopsis.
2. **Text Analysis Studio (`TextAnalysis.jsx`):**
   - Direct conversational text input textarea with live word and character counters.
   - Script-aware language selection (`auto`, `English`, `Hindi`, `Hinglish`, `Telugu`).
   - Clean, fixed status badge: `MODEL: XLM-RoBERTa (Transformer)` confirming sole model operation.
   - Demo scenario palette populated from `GET /api/demos`.
   - Clear input action, submission button, and 7-stage animated pipeline display.
3. **Voice Analysis Studio (`VoiceAnalysis.jsx`):**
   - Dual input: Live browser microphone recorder (`AudioRecorder.jsx`) via HTML5 MediaStream Recording API and drag-and-drop audio file uploader.
   - Supported extensions: `.wav`, `.mp3`, `.ogg`, `.m4a`, `.webm`, `.aac`, `.flac`.
   - Speech language selector with auto-detection default.
   - Expandable audio diagnostic drawer displaying audio duration, original format, native sample rate, channel count, and speech detection status.
4. **Telemetry & Analytics Dashboard (`Dashboard.jsx`):**
   - Real-time aggregate telemetry queried from `GET /api/stats`.
   - Key metric cards: Total Analyses, Scam Detections, Digital Arrest Flagged Cases, High-Risk Detections.
   - Recharts visual graphs: Threat Severity Distribution (Bar chart), Scam Category Breakdown (Pie chart), and Language Diversity (Bar chart).
5. **Session Audit History (`History.jsx`):**
   - Tabular log of historical analyses queried from `GET /api/history`.
   - Privacy guarantee: displays timestamps, detected language, risk tier, classification label, and duration; **never displays or stores raw text or audio**.
   - One-click privacy purge button invoking `DELETE /api/history`.
6. **Academic Specifications (`About.jsx`):**
   - Formal capstone project specifications, executive abstract, deployed XLM-RoBERTa telemetry, per-language evaluation table, and ethical disclaimers.

---

### 3. Backend API Gateway & Endpoint Routing

The backend is structured as an asynchronous FastAPI application in `backend/app/main.py` served via Uvicorn on port `8000`.

#### Complete Endpoint Reference

| Method | Endpoint | Request Schema | Response Schema | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/api/health` | None | `{status, project_title, model_loaded, selected_model, whisper_ready}` | System liveness, model memory status, and Whisper readiness check |
| `GET` | `/api/models/info` | None | `{selected_model, architecture, test_metrics, available_models, ...}` | Serialized model metadata, performance metrics, and category lists |
| `POST` | `/api/analyze/text` | `TextAnalysisRequest` | `AnalysisResponse` | Full textual pipeline: language ID, cleaning, XLM-RoBERTa inference, indicators, risk |
| `POST` | `/api/analyze/audio` | `multipart/form-data` | `AnalysisResponse` | Full acoustic pipeline: validation, FFmpeg normalization, Whisper STT, text analysis |
| `GET` | `/api/history` | `limit: int, offset: int` | `List[HistoryItem]` | Paginated query of privacy-preserving audit records |
| `DELETE` | `/api/history` | None | `{success: True, message: "History cleared"}` | Complete purge of database history records |
| `GET` | `/api/stats` | None | `StatsResponse` | Aggregate telemetry metrics for frontend dashboard |
| `GET` | `/api/demos` | None | `List[DemoPreset]` | Curated sample scenarios with expected risk tiers |

---

### 4. Text Preprocessing & Linguistic Pipeline

Implemented in `ml/preprocessing/pipeline.py` via `TextPreprocessor`. Operates identically across offline training and real-time online inference.

#### Step-by-Step Processing Pipeline
1. **Unicode NFC Normalization:** Converts composite characters and diacritics into canonical precomposed forms via `unicodedata.normalize("NFC", text)` to ensure consistent Indic conjunct matching.
2. **Speaker Tag Stripping:** Removes dialogue turn markers such as `Speaker 1:`, `Caller:`, `Victim:` via regex: `r"Speaker\s*\d+\s*:\s*"`.
3. **Semantic Entity Masking:** Preserves structural intent while generalizing dynamic values:
   - URLs: `r"https?://\S+|www\.\S+"` $\rightarrow$ `<URL>`
   - Email: `r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"` $\rightarrow$ `<EMAIL>`
   - Phone Numbers: `r"\b(?:\+91|91)?[-.\s]?[6-9]\d{9}\b"` $\rightarrow$ `<PHONE>`
   - Financial Amounts: `r"(?:₹|rs\.?|inr)\s*[\d,]+(?:\.\d+)?|\b\d+[\d,]*\s*(?:rupees|lakh|crore|hazaar)\b"` $\rightarrow$ `<AMOUNT>`
4. **Script-Preserving Cleaning:** Converts Latin characters to lowercase while retaining Indic scripts:
   - Devanagari Unicode Block: `\u0900 - \u097F`
   - Telugu Unicode Block: `\u0C00 - \u0C7F`
   - Word Characters: `\w`
   - Semantic Tag Delimiters: `< >`
5. **Whitespace Normalization:** Compresses multi-space sequences, tabs, and line breaks into a single space via `r"\s+"`.

---

### 5. Acoustic Processing & Faster-Whisper Speech Recognition

Implemented in `backend/app/services/audio_service.py` via `AudioService`.

#### Workflow Execution
1. **Format Validation:** Enforces allowed audio file types: `.wav`, `.mp3`, `.ogg`, `.opus`, `.m4a`, `.webm`, `.aac`, `.flac`, `.mp4`. Rejects executable or unknown payloads with HTTP 400.
2. **Size & Duration Constraints:** Enforces max file size of $25\text{ MB}$ and max duration of $600\text{ seconds}$ ($10\text{ minutes}$).
3. **FFmpeg Transcoding:** Normalizes any inbound codec into standard $16\text{ kHz}$ Mono 16-bit PCM WAV using command:
   ```bash
   ffmpeg -y -i <input_path> -ar 16000 -ac 1 -c:a pcm_s16le <output_wav>
   ```
4. **Silence & Energy Verification:** Computes Root Mean Square (RMS) energy over PCM frames:
   $$\text{RMS} = \sqrt{\frac{1}{N} \sum_{i=1}^N x_i^2}$$
   If $\text{RMS} < 0.001$, the file is flagged as pure silence, returning HTTP 422 with diagnostic explanation.
5. **Faster-Whisper Transcription:** Loads `WhisperModel("base", device="cpu", compute_type="int8")`. Transcribes speech segments with beam size 5, returning concatenated transcript text, detected audio language code, and duration.
6. **Pipeline Hand-off:** Transcribed text is forwarded directly to `TextPreprocessor` and `ScamPredictor`.

---

### 6. XLM-RoBERTa Transformer Inference Engine

Implemented in `ml/inference/predict.py` via `ScamPredictor` singleton.

#### Inference Pipeline Execution
1. **Model Loading:** Checkpoint loaded from `models/xlm_roberta/` using Hugging Face `AutoModelForSequenceClassification` and `AutoTokenizer`.
2. **Subword Tokenization:** SentencePiece tokenizes cleaned text with truncation to 128 tokens, generating PyTorch tensors: `input_ids` and `attention_mask`.
3. **Forward Pass:** Model executes evaluation mode (`model.eval()`) under `torch.no_grad()` on PyTorch CPU threads.
4. **Softmax Normalization:**
   $$P(\text{Scam}) = \frac{e^{z_1}}{e^{z_0} + e^{z_1}}, \quad P(\text{Legitimate}) = \frac{e^{z_0}}{e^{z_0} + e^{z_1}}$$
5. **Latency Tracking:** Measures elapsed inference latency in milliseconds via high-resolution `time.perf_counter()`.
6. **Secondary Category Attribution:** Feeds text through TF-IDF and `category_classifier.joblib` to predict fine-grained threat taxonomy (`police_digital_arrest`, `bank_kyc`, etc.).

---

### 7. Rule-Based Digital Arrest Indicator Engine

Implemented in `backend/app/services/indicator_engine.py` via `DigitalArrestIndicatorEngine`.

#### The 6 Extortion Dimensions & Patterns

1. **Authority Impersonation (`AUTH_IMPERSONATION`, Severity: High):**
   - *Logic:* Claims to represent CBI, ED, Police, Customs, Supreme Court, TRAI, Interpol.
   - *Regex Patterns:* `\b(?:cbi|enforcement directorate|ed officer|cyber\s*crime|customs|supreme\s*court|police|dcp|acp|thana)\b`
   - *Indic:* `(?:सीबीआई|ईडी|पुलिस|कस्टम्स|साइबर\s*क्राइम|थाना)` / `(?:పోలీస్|సిబిఐ|ఈడి|కస్టమ్స్|కోర్టు)`
2. **Arrest & Legal Threats (`ARREST_LEGAL_THREAT`, Severity: Critical):**
   - *Logic:* Threats of arrest warrants, non-bailable warrants, FIRs, detention.
   - *Regex Patterns:* `\b(?:digital\s*arrest|under\s*arrest|arrest\s*warrant|non[- ]bailable\s*warrant|fir\s*registered)\b`
   - *Indic:* `(?:डिजिटल\s*अरेस्ट|गिरफ्तार|वारंट|जेल|मुकदमा|एफआईआर)` / `(?:డిజిటల్\s*అరెస్ట్|అరెస్ట్|వారెంట్|జైలు)`
3. **Video-Call Surveillance & Isolation (`VIDEO_CALL_ISOLATION`, Severity: Critical):**
   - *Logic:* Demands victim remain on Skype/WhatsApp video call, keep camera active, lock doors.
   - *Regex Patterns:* `\b(?:stay\s*on\s*video\s*call|keep\s*camera\s*on|do\s*not\s*disconnect|skype\s*call|virtual\s*custody)\b`
   - *Indic:* `(?:वीडियो\s*कॉल\s*पर\s*रहें|कैमरा\s*ऑन|कॉल\s*मत\s*काटना)` / `(?:వీడియో\s*కాల్|కెమెరా\s*ఆన్|కాల్\s*కట్\s*చేయవద్దు)`
4. **Fabricated Charges (`FABRICATED_CHARGES`, Severity: High):**
   - *Logic:* Fake allegations of narcotics in courier parcels, money laundering, Aadhaar identity theft.
   - *Regex Patterns:* `\b(?:parcel\s*contains\s*(?:drugs|mdma|contraband)|money\s*laundering|sim\s*cards\s*issued)\b`
   - *Indic:* `(?:नशीले\s*पदार्थ|मनी\s*लॉन्ड्रिंग|आधार\s*दुरुपयोग|ड्रग्स)` / `(?:డ్రగ్స్|మనీ\s*లాండరింగ్|ఆధార్\s*దుర్వినియోగం)`
5. **Financial Demands (`FINANCIAL_DEMAND`, Severity: High):**
   - *Logic:* Demands for fund transfers, bail security, payments to 'RBI safe accounts', OTPs.
   - *Regex Patterns:* `\b(?:transfer\s*(?:money|funds)|rbi\s*(?:verification|safe)\s*account|security\s*deposit|otp|upi)\b`
   - *Indic:* `(?:पैसे\s*भेजें|खाते\s*में\s*जमा|ओटीपी|यूपीआई|जमानत)` / `(?:డబ్బులు\s*పంపండి|ఖాతాలో\s*డిపాజిట్|ఓటీపీ)`
6. **Urgency & Coercive Pressure (`URGENCY_PRESSURE`, Severity: Medium):**
   - *Logic:* Extreme time limits (10/15 minutes) preventing consultation with relatives or legal counsel.
   - *Regex Patterns:* `\b(?:immediately|right\s*now|within\s*(?:5|10|15|20|30)\s*minutes|urgent\s*action)\b`
   - *Indic:* `(?:तुरंत|अभी\s*के\s*अभी|१०\s*मिनट|जल्द\s*से\s*जल्द)` / `(?:వెంటనే|ఇప్పుడే|తక్షణమే)`

---

### 8. Multi-Factor Composite Risk Engine

Implemented in `backend/app/services/risk_engine.py` via `RiskEngine`.

#### Mathematical Formulation
The holistic composite threat score $S \in [0, 100]$ is computed as:
$$S = \text{clip}\left( P(\text{Scam}) \cdot W_{\text{ML}} + \sum_{i \in \mathcal{I}} W_{\text{sev}}(i) + \Delta_{\text{DA}}, \, 0, \, 100 \right)$$

Where:
- $P(\text{Scam}) \in [0.0, 1.0]$ is the calibrated posterior probability from XLM-RoBERTa.
- $W_{\text{ML}} = 45.0$ represents the base statistical classification weight.
- $\mathcal{I}$ is the set of triggered rule indicators.
- $W_{\text{sev}}$ assigns integer penalties based on severity:
  - $\text{Critical} = 25$
  - $\text{High} = 18$
  - $\text{Medium} = 10$
  - $\text{Low} = 5$
- $\Delta_{\text{DA}} = 15$ is a non-linear compound escalation penalty triggered when:
  $$(\text{AUTH\_IMPERSONATION} \land \text{ARREST\_LEGAL\_THREAT}) \lor (\text{VIDEO\_CALL\_ISOLATION} \land \text{ARREST\_LEGAL\_THREAT}) \lor (\text{ARREST\_LEGAL\_THREAT} \land \text{FINANCIAL\_DEMAND})$$

#### Boundary Rules
- If $P(\text{Scam}) < 0.5$ and $|\mathcal{I}| = 0$, $S \le 20$ (guaranteed Low Risk).
- If $P(\text{Scam}) \ge 0.5$ and $|\mathcal{I}| = 0$, $S \in [35, 60]$ (Suspicious to Moderate Risk).
- If compound Digital Arrest pattern is detected, $S \ge 76$ (guaranteed Very High Risk).

---

### 9. Privacy-Preserving Database Architecture

Implemented in `backend/app/db/database.py` utilizing SQLite3 (`backend/data/scam_detection.db`).

#### Schema Definition
```sql
CREATE TABLE IF NOT EXISTS analysis_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    input_type TEXT NOT NULL,         -- 'text' or 'voice'
    detected_language TEXT NOT NULL,  -- 'English', 'Hindi', 'Telugu', 'Hinglish'
    classification TEXT NOT NULL,     -- 'Scam' or 'Legitimate'
    scam_category TEXT NOT NULL,      -- 'police_digital_arrest', 'bank_kyc', 'none'
    risk_level TEXT NOT NULL,         -- 'LOW', 'SUSPICIOUS', 'HIGH', 'VERY HIGH'
    risk_score INTEGER NOT NULL,      -- 0 to 100
    model_confidence REAL NOT NULL,   -- 0.0 to 1.0
    indicator_count INTEGER NOT NULL,
    is_digital_arrest INTEGER NOT NULL DEFAULT 0,
    duration_seconds REAL DEFAULT 0.0
);
```

#### Privacy Guarantees
- **Zero Raw Data Retention:** The table intentionally omits raw message text, user phone numbers, speaker voice prints, or acoustic waveform blobs.
- **Ephemeral Audio Storage:** Audio uploaded to `/api/analyze/audio` is written to a temporary operating system file (`tempfile.NamedTemporaryFile`) and deleted immediately upon transcription completion.
- **Right to Erasure:** Users can instantly purge all session history using the UI Purge button, executing `DELETE FROM analysis_history`.
