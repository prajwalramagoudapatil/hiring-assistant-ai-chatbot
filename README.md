# Hiring Assistant AI Chatbot (TalentScout)

A Streamlit-based AI hiring assistant that guides candidates through an adaptive technical interview and evaluates responses via LLM scoring. Candidate profiles are pseudonymized and stored in SQLite for GDPR-friendly tracking.

## 🔎 Project Overview

- `app.py` - Streamlit frontend with chat flow.
- `state_manager.py` - Manages onboarding state machine and candidate data collection.
- `interview_manager.py` - Manages adaptive interview logic, question generation, and answer evaluation.
- `llm_engine.py` - Wraps LLM request logic.
- `storage_manager.py` - SQLAlchemy models and persistence.
- `prompts.py` - Shared prompt templates (if present).
- `session_manager.py` - Session management utilities.

## 🚀 Features

- Multi-step guided onboarding prompting candidate name/email/phone/role/experience and tech stack.
- Adaptive theme-based question generation with per-stack question limits.
- LLM-based answer scoring (0-10), difficulty adjustments and feedback.
- Anonymized candidate profile storage (`SHA-256` hashing of PII).
- SQL models: `Candidate`, `InterviewStep`.
- Local SQLite DB: `talentscout.db`.

## 🧩 Dependencies

- Python 3.10+
- `streamlit`
- `sqlalchemy`
- `python-dotenv`
- `openai` (Groq OpenAI-compatible client)

Install with:

```bash
pip install -r requirements.txt
```

If no `requirements.txt`, install manually:

```bash
pip install streamlit sqlalchemy python-dotenv openai
```

## 🛠️ Configuration

Create `.env` at project root with:

```env
GROQ_API_KEY=your_api_key_here
```

## ⚙️ Run

```bash
streamlit run app.py
```

Then open the URL shown in your terminal (usually `http://localhost:8501`).

## 🧪 Tests

Run tests via `pytest`:

```bash
pytest -q
```

Project contains tests under `tests/` including:
- `test_hiring_bot.py`
- `test_llm.py`
- `test_state_manager.py` / `test_state_manager_2.py`
- `test_storage_manager.py`
- `t_interview_manager.py`

## 🗄️ Storage

SQLite DB `talentscout.db` with tables:
- `candidates`
- `interview_steps`

Model highlights:
- Candidate PII hashed (`name_hash`, `email_hash`, `phone_hash`).
- Candidate professional fields: `position`, `experience`, `location`, `tech_stack`.
- Interview steps store question, answer, score, difficulty, feedback.

## 🛡️ GDPR / Privacy

- Candidate PII is hashed using `hashlib.sha256` in `save_candidate_profile`.
- Email hash is unique.

## 🛠️ Notes

- In `interview_manager.py`, `evaluate_answer` expects strict JSON format from LLM; response cleanup is done with regex and fallback handlers.
- `InterviewStep = InterviewStep` in `storage_manager.py` is unnecessary and can be removed.

## 📌 Optional Improvements

- Add retries for LLM calls.
- Improve JSON parsing in `InterviewManager.clean_json_string`.
- Add Dockerfile and GitHub Actions.
- Add strong schema constraints for valid fields and status.

---

## 🧾 License

Add a license file (MIT or your choice) as needed.
