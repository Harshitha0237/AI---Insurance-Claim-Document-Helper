# ClaimBuddy: AI Insurance Claim Assistant

**ClaimBuddy** is a complete, production-ready, industry-level health insurance claims companion. It helps users understand policy clauses, audits hospital bills and discharge sheets using Generative AI (Groq API + Llama 3.3 70B), generates customized checklists, and translates answers into multiple regional languages.

---

## Key Features

1. **AI Claim Assistant Chatbot**:
   - Strictly answers questions about health insurance (cashless claims, reimbursement, network hospitals, deductibles).
   - Gracefully rejects irrelevant queries.
   - Built-in text-to-speech (read responses aloud) and speech recognition (speech-to-text input).
2. **Document Compliance Auditor (OCR)**:
   - Upload PDF, Word (DOCX), or images.
   - AI evaluates the text for missing doctor signatures, billing errors, and inconsistent dates.
   - Provides summary details and improvement suggestions.
3. **Checklist Generator Engine**:
   - Generates document lists dynamically for Cashless, Reimbursement, General Hospitalization, Surgery, or Emergency categories.
   - Supports checkbox tracking and PDF downloads (ReportLab generated).
4. **Dual-Theme Support**:
   - Premium ChatGPT-style design interface.
   - Toggles light and dark mode smoothly.
5. **Admin Portal**:
   - Dedicated dashboard displaying user counts, total claim requests, chat logs, and uploaded files.
   - Doughnut charts showing user ratings distribution.
   - Secure Ajax-driven user deletion controls.

---

## Project Structure

```text
insurance-ai/
├── app.py                     # App Initialization, admin routes & error handlers
├── config.py                  # Global configurations and directories loading
├── requirements.txt           # Python dependencies list
├── .env.example               # Environmental configurations template
├── database.db                # Auto-generated SQLite database
├── database/
│   └── db.py                  # SQLAlchemy db instantiation
├── models/
│   ├── user.py                # User details, role, and password hashing helpers
│   ├── history.py             # Chat logs and star ratings feedback
│   └── claim.py               # Claims and uploaded docs schemas
├── routes/
│   ├── auth.py                # Login, signup, reset password and profile
│   ├── chatbot.py             # Message processing, rating, and transcript PDFs
│   ├── checklist.py           # Checklist view and PDF downloads
│   ├── upload.py              # File upload validation and details getter
│   └── dashboard.py           # Dashboard stats and mock claim submissions
├── services/
│   ├── groq_service.py        # Groq SDK controller and mock fallback
│   ├── prompt_builder.py      # System prompting and memory context compiler
│   ├── insurance_service.py   # Terms dictionary and comparison calculator
│   ├── checklist_service.py   # Checklists mapping and ReportLab PDF layout
│   ├── pdf_service.py         # PDF/Word text parsers, OCR wrapper, and AI auditor
│   └── voice_service.py       # Audio placeholders
├── static/
│   ├── css/
│   │   └── style.css          # Theme stylesheets and chat animations
│   └── js/
│   │   └── main.js           # AJAX handlers, Web Speech, and SweetAlert actions
├── templates/                 # All HTML templates
│   ├── index.html
│   ├── login.html
│   ├── dashboard.html
│   ├── chatbot.html
│   ├── checklist.html
│   ├── upload.html
│   └── admin.html
└── tests/
    └── test_app.py            # Unit test suite (user, DB, models, routes)
```

---

## Local Installation

### 1. Clone & Set Workspace
Make sure your directory is set inside the workspace:
```bash
cd C:\Users\rafi1\.gemini\antigravity-ide\scratch\insurance-ai
```

### 2. Configure Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup Environment Variables
Rename `.env.example` to `.env` and fill in your Groq API key:
```env
SECRET_KEY=supersecretkeyclaimassistant
GROQ_API_KEY=your_actual_groq_api_key
DATABASE_URL=sqlite:///database.db
PORT=5000
```
*(If no GROQ_API_KEY is provided, ClaimBuddy runs on a simulated offline mock mode).*

### 5. Launch the Server
```bash
python app.py
```
Open [http://localhost:5000](http://localhost:5000) in your browser. The SQLite database will be initialized automatically on launch.

---

## Run Verification Tests

Run the test suite to verify endpoints and operations:
```bash
python -m unittest discover -s tests
```

---

## Containerization & Deployment

### Docker Run
To run in a containerized environment (which automatically configures the OCR system libraries):
```bash
docker build -t claimbuddy .
docker run -p 5000:5000 --env-file .env claimbuddy
```

### Deploy to Render
The codebase includes pre-configured deployment targets:
- `Procfile`: Configured to launch using `gunicorn app:app`.
- `render.yaml`: Automatically configures requirements building and binds key variables.
- Connect your GitHub repo, select **Blueprint** environment, and deploy using `render.yaml`.
