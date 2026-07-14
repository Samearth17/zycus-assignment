# AI Support Triage & TAM Account Brief Platform

A FastAPI application implementing intelligent support ticket triage and TAM account health summarization using deterministic rules, hybrid knowledge base retrieval, and generative AI classification.

## Overview

This platform combines rule-based urgency detection with LLM-powered ticket classification and TAM-focused account briefing to accelerate support workflows and improve customer account management.

**Key Features:**
- Structured ticket triage with urgency scoring and issue categorization
- Deterministic fallback classification when LLM APIs are unavailable
- Hybrid knowledge base retrieval with TF-IDF and keyword boosting
- TAM account brief generation with risk flagging and evidence-based recommendations
- Graceful error handling and safe degradation when LLM APIs unavailable
- Comprehensive test coverage with triage and account brief test suites

---

## Task 1: Ticket Triage

**What it does:**
Classifies incoming support tickets into structured categories with deterministic urgency scoring and LLM-powered enrichment.

**API Endpoint:** `POST /triage`

**Request Example:**
```json
{
  "subject": "Production SSO completely unavailable",
  "body": "All users across our company are blocked from logging in through SSO. This is affecting production."
}
```

**Response Example:**
```json
{
  "product_area": "Authentication",
  "issue_category": "Bug",
  "urgency": "P1",
  "reasoning": "Production outage with complete service unavailability",
  "known_issue": true,
  "matched_document": "knowledge-base/authentication-sso.md",
  "kb_similarity_score": 0.87,
  "kb_retrieval_score": 0.71,
  "recommended_team": "Platform Security Team",
  "draft_response": "We are treating this as our highest priority...",
  "urgency_signals": ["production down", "completely unavailable", "all users", "blocked"]
}
```

**Key Features:**
- **Urgency Scoring:** Deterministic rule-based scoring using keyword signals (critical=4pts, high=2pts, medium=1pt). P1 ≥6pts, P2 ≥4pts, P3 ≥2pts, P4 <2pts
- **Issue Classification:** Categorizes into Bug, Performance, Billing, How-To, Feature Request, Data Loss, etc.
- **Known Issue Detection:** Retrieves matching KB documents for common issues
- **Smart Merging:** Combines rule-based urgency with LLM classification, preferring lower severity for ambiguous cases
- **Fallback Path:** Works without Gemini API by using deterministic rules

- **Evaluation Results:**
- Task 1 tests 5 realistic triage scenarios (production outage, billing, how-to, performance, ambiguous)
- Scoring is based on matching expected fields; missing fields reduce quality scores
- Ambiguous/vague tickets default to P4 severity

---

## Task 2: TAM Account Brief

**What it does:**
Generates executive-ready account health briefs with recent ticket analysis, risk flagging, and actionable talking points.

**API Endpoint:** `GET /accounts/{account_id}/brief`

**Response Example:**
```json
{
  "account_id": "ACC-3336",
  "sections": {
    "executive_summary": "Omni Consumer Products has 1 relevant tickets in the recent window and 0 remain open.",
    "open_risks": [
      "TK-88001 — severe_unresolved_issue: The issue is severe and still unresolved, increasing account risk."
    ],
    "recommended_tam_talking_points": [
      "Confirm renewal readiness and usage trends for the Business account before the renewal date.",
      "Review the most recent support themes to identify whether the customer needs proactive engagement.",
      "Use the flagged tickets as concrete evidence to discuss executive sponsorship and remediation.",
      "Offer a short remediation plan that prioritises stability, adoption, and clearer onboarding."
    ]
  },
  "risk_flags": [
    {
      "ticket_id": "TK-88001",
      "risk_type": "severe_unresolved_issue",
      "justification": "The issue is severe and still unresolved, increasing account risk.",
      "quote": "Data sync failures affecting production"
    }
  ]
}
```

**Key Features:**
- **Account Health Analysis:** Combines account metadata with recent ticket history
- **Risk Flagging:** Detects P1 unresolved, churning, and adoption issues
- **Evidence Grounding:** All risk summaries cite exact ticket quotes
- **Graceful Degradation:** Returns appropriate errors for missing/incomplete accounts
- **Executive Ready:** Sections organized for quick briefing prep

- **Evaluation Results:**
- Task 2 tests 5 scenarios: known account, missing account, empty ID, and edge cases
- TAM briefs are generated from 90-day ticket history
- Risk flags are only included if detected; healthy accounts show no risks

---

## Architecture & Pipeline Flow

```
Support Ticket
       ↓
   [TRIAGE SERVICE]
       ├─→ Rule-based urgency scorer
       ├─→ Hybrid KB retriever (TF-IDF + keywords)
       ├─→ LLM ticket classifier (Gemini or deterministic fallback)
       └─→ Urgency merge logic
       ↓
   Structured Triage Output
   (product_area, category, urgency, team, draft response)


Account Query
       ↓
   [ACCOUNT BRIEF SERVICE]
       ├─→ Load account metadata
       ├─→ Fetch recent tickets (7-day window)
       ├─→ Risk detection & flagging
       ├─→ Generate sections
       └─→ Format for TAM delivery
       ↓
   Structured Account Brief
   (executive_summary, open_risks, talking_points)
```

---

## Tech Stack

- **Runtime:** Python 3.14
- **Framework:** FastAPI with Pydantic models for validation
- **LLM:** Google Generative AI (Gemini 2.5 Flash) with deterministic fallback
- **ML/Search:** scikit-learn TF-IDF, custom keyword boosting
- **Data:** JSON flat files (accounts.json, tickets.json)
- **Knowledge Base:** Markdown documents with title-based indexing
- **Testing:** pytest for unit and integration tests
- **Optional UI:** Streamlit dashboard (included)
- **Deployment:** GitHub Actions CI/CD

**Key Dependencies:**
```
fastapi          - REST API framework
uvicorn          - ASGI server
google-generative-ai  - Gemini LLM client
scikit-learn     - TF-IDF vectorization
python-dotenv    - Environment configuration
pydantic         - Data validation
pytest           - Testing framework
```

---

## Project Structure

```
starter-repo/
├── app/
│   ├── main.py                    # FastAPI app & routes
│   ├── llm/
│   │   ├── client.py              # Gemini client + deterministic fallback
│   │   └── prompts.py             # Prompt templates & versioning
│   ├── services/
│   │   ├── triage_service.py      # Ticket triage orchestration
│   │   ├── retrieval_service.py   # Hybrid KB retrieval
│   │   ├── urgency_engine.py      # Rule-based urgency scoring
│   │   └── account_brief_service.py  # TAM account brief generation
│   ├── models/
│   │   └── triage.py              # Pydantic schemas
│   └── data/
│       └── loader.py              # Data loading utilities
├── data/
│   ├── accounts.json              # Account metadata
│   └── tickets.json               # Support tickets
├── knowledge-base/                # KB documents
│   ├── authentication-sso.md
│   ├── billing-and-plans.md
│   ├── onboarding-guide.md
│   ├── products/ (5 product docs)
│   └── troubleshooting/ (2 guides)
├── evals/
│   ├── triage_cases.json          # Test cases for triage
│   ├── tam_cases.json             # Test cases for account brief
│   ├── scoring.py                 # Evaluation logic
│   └── run_evals.py               # Eval harness
├── tests/
│   └── test_*.py                  # Regression tests
├── .github/workflows/
│   └── ci.yml                     # CI/CD pipeline
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment template
├── .gitignore                     # Git exclusions
├── DESIGN.md                      # Technical design & rationale
├── PROMPT_CHANGELOG.md            # Prompt version history
├── eval_report.json               # Evaluation results (JSON)
├── eval_report.md                 # Evaluation results (Markdown)
└── README.md                      # This file
```

---

## Setup & Installation

### 1. Create Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp .env.example .env
# Edit .env with your settings (optional GEMINI_API_KEY)
```

The `.env` file is optional. The application works without a Gemini API key.

```
# .env (optional)
GEMINI_API_KEY=your_api_key_here
DEBUG=false
PORT=8000
```

### 4. Start the Application

**Single Command to Start:**
```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **Base URL:** `http://localhost:8000`
- **Swagger Docs:** `http://localhost:8000/docs`
- **ReDoc Docs:** `http://localhost:8000/redoc`

---

## API Usage

### Health Check

```bash
curl http://localhost:8000/health
```

**Response:**
```json
{"status": "healthy"}
```

---

### Triage Endpoint

**POST /triage**

```bash
curl -X POST http://localhost:8000/triage \
  -H "Content-Type: application/json" \
  -d '{
    "subject": "Dashboard is loading very slowly",
    "body": "Our analytics dashboard takes 45 seconds to load. This is affecting our daily reporting."
  }'
```

**Response:**
```json
{
  "product_area": "Performance",
  "issue_category": "Performance",
  "urgency": "P3",
  "reasoning": "Performance degradation detected but not a complete outage",
  "known_issue": false,
  "matched_document": null,
  "kb_similarity_score": 0.0,
  "kb_retrieval_score": 0.0,
  "recommended_team": "Product Support",
  "draft_response": "Thanks for flagging this issue. We are reviewing...",
  "urgency_signals": ["latency", "slow"]
}
```

---

### Account Brief Endpoint

**GET /accounts/{account_id}/brief**

```bash
curl http://localhost:8000/accounts/ACC-3336/brief
```

**Success Response:**
```json
{
  "account_id": "ACC-3336",
  "sections": {
    "executive_summary": "Omni Consumer Products has ...",
    "open_risks": [...],
    "recommended_tam_talking_points": [...]
  },
  "risk_flags": [...]
}
```

**Error Response (Missing Account):**
```json
{
  "account_id": "ACC-9999",
  "error": "account_not_found",
  "message": "No account was found for the supplied account ID."
}
```

---

### Swagger Documentation

Interactive API documentation available at:
```
http://localhost:8000/docs
```

Try out endpoints directly in the browser using Swagger UI.

---

## Evaluation & Testing

### Run Regression Tests

```bash
pytest -q
```

**Expected Output:**
```
4 passed, 1 warning in X.XXs
```

### Run Full Evaluation Suite

```bash
python evals/run_evals.py
```

This generates evaluation results and updates `eval_report.md`.

### View Evaluation Results

```bash
cat eval_report.md
```

**Current Evaluation Results:**

| Metric | Task 1 (Triage) | Task 2 (Account Brief) |
|--------|---|---|
| Test Cases | 5 | 5 |

**Detailed Results:** See [eval_report.md](eval_report.md)

---

## Technical Details

### Hybrid Knowledge Base Retrieval

The retrieval system combines multiple scoring signals:

1. **TF-IDF Similarity**
   - Vectorizes ticket text and KB documents using unigrams and bigrams
   - Computes cosine similarity
   - Base score for relevance ranking

2. **Keyword Boosting**
   - Domain keywords: "SSO", "billing", "performance", "integration", etc.
   - Matched keywords add up to +0.24 to the score
   - Prevents keyword spam by capping boost

3. **Title Overlap**
   - Matching query terms in document titles add +0.04
   - Prioritizes documents with relevant titles

4. **Term Overlap**
   - Additional boost for query-document term overlap
   - Adds up to +0.08

**Known Issue Detection Threshold:**
- Requires `retrieval_score >= 0.16` OR `keyword_hits >= 2`

See [retrieval_service.py](app/services/retrieval_service.py) for exact weights and implementation.

---

### Deterministic Urgency Guardrail

Prevents false escalations using keyword-based rule engine:

```
CRITICAL (P1):  score >= 6 pts   # "production down", "data loss", "all users"
HIGH (P2):      score >= 4 pts   # "blocked", "failing", "urgent"
MEDIUM (P3):    score >= 2 pts   # "slow", "degraded", "intermittent"
LOW (P4):       score <  2 pts   # No matching signals
```

**Signal Weights:**
- Critical keywords: 4 points each
- High keywords: 2 points each
- Medium keywords: 1 point each

**Smart Merging Strategy:**
- If both LLM and rules suggest P4 → Use P4 (trust rules for low-severity)
- If LLM suggests escalation but rules don't → Use P3 (conservative)
- If both P1-P3 → Use minimum (rules as safety net)

This prevents vague tickets like "We have a problem" from being incorrectly escalated to P1.

See [urgency_engine.py](app/services/urgency_engine.py) for scoring rules.

---

### TAM Risk & Evidence Grounding

Every risk flag includes evidence from source tickets:

```json
{
  "ticket_id": "TK-88001",
  "risk_type": "severe_unresolved_issue",
  "justification": "The issue is severe and still unresolved, increasing account risk.",
  "quote": "Data sync failures affecting production"
}
```

**Key Requirement:** All quotes are exact substrings from original ticket subject/body.

**Risk Types:**
- `severe_unresolved_issue`: P1 ticket unresolved >2 days
- `churning_account`: Usage declining + multiple issues
- `adoption_blocker`: Multiple issues in primary product

See [account_brief_service.py](app/services/account_brief_service.py) for risk detection.

---

### Prompt Versioning

LLM prompt is version-tracked for audit trail:

- **Current Version:** 1.1
- **Last Updated:** 2026-07-15
- **Key Changes:** Fixed how-to vs onboarding classification

See [PROMPT_CHANGELOG.md](PROMPT_CHANGELOG.md) for full history.

---

## CI/CD Pipeline

GitHub Actions workflow (`.github/workflows/ci.yml`) runs continuous integration:

1. Lint & format checks (optional)
2. Dependency validation
3. Unit tests (pytest)
4. Evaluation suite

Triggered on:
- Push to main
- Pull requests
- Manual workflow dispatch

Note: Deployment is not configured in the base workflow.

---

## Streamlit Dashboard (Optional)

Interactive UI for testing:

```bash
streamlit run app/streamlit_app.py
```

Features:
- Real-time triage input form
- Account brief lookup
- Result display with highlighting
- Copy-to-clipboard for JSON

**Requires:** `pip install streamlit` (optional dependency)

---

## Known Limitations

1. **Knowledge Base Scale**
   - Current TF-IDF with markdown files suitable for <1000 docs
   - For enterprise scale, consider Elasticsearch or vector database

2. **Account Data Format**
   - Uses flat JSON files
   - For CRM integration, swap loader to use API calls

3. **LLM Fallback**
   - Deterministic fallback is rule-based, may miss subtle categories
   - Recommend domain-specific prompt tuning for production

4. **Ticket Window**
   - TAM briefs use 7-day window
   - For trend analysis, extend window or add trend detection

5. **Risk Flagging**
   - Uses heuristic rules
   - ML-based anomaly detection could improve precision

6. **Rate Limiting**
   - Not implemented in base version
   - Add before multi-tenant deployment

---

## Architecture & Design Rationale

For detailed architectural decisions, trade-offs, and performance considerations:

See [DESIGN.md](DESIGN.md)

---

## Testing & Quality

### Run Regression Suite

```bash
pytest -v  # Verbose output
pytest --cov=app tests/  # With coverage
```

### Run Specific Test

```bash
pytest tests/test_triage.py::test_production_outage -v
```

---

## Security & Secrets

**Before Deployment:**

1. Verify no secrets in code:
```bash
grep -r "GEMINI_API_KEY=" . --exclude-dir=.git
grep -r "sk-" . --exclude-dir=.git
```

2. Confirm `.env` is gitignored:
```bash
cat .gitignore | grep ".env"
```

3. Best practices:
   - Never commit `.env` files
   - Use environment-specific configurations
   - Rotate API keys regularly
   - Use VPC/private endpoints in production

---

## Troubleshooting

### Import Error: "ModuleNotFoundError: No module named 'app'"

Ensure you're running from the repository root:
```bash
cd /path/to/starter-repo
python -m uvicorn app.main:app --reload
```

### Gemini API Not Available

The application falls back to deterministic classification automatically. Check `.env` for API key if using Gemini.

### Tests Fail with "No module named 'pytest'"

Install test dependencies:
```bash
pip install pytest
```

Or ensure full requirements are installed:
```bash
pip install -r requirements.txt
```

---

## Contributing

1. Create a feature branch from `main`
2. Make changes and add tests
3. Run full test suite: `pytest`
4. Run evals: `python evals/run_evals.py`
5. Commit with clear messages
6. Open pull request

---

## Support & Documentation

- **API Docs:** Swagger at `http://localhost:8000/docs` when running
- **Architecture:** See [DESIGN.md](DESIGN.md)
- **Evaluation:** See [eval_report.md](eval_report.md)
- **Prompt History:** See [PROMPT_CHANGELOG.md](PROMPT_CHANGELOG.md)
- **Service Code:** Inspect `app/services/*.py`

---

## License

[Add your license information here]

---

**Status:** ✅ Fully Implemented  
**Last Updated:** 2026-07-15  
**Python Version:** 3.10+  
**Data:** Original supplied dataset (no modifications)
