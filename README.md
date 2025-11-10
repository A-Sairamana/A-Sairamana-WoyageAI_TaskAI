# 🧠 AI Follow-Up Question Generator

A **FastAPI-based backend** that generates **exactly two concise, professional follow-up questions** (each with a short rationale) from an interviewer’s question and a candidate’s answer.  
Built as part of the **Woyage AI – AI Engineer Exercise**.

---

## 🎯 Objective
Design a single POST endpoint that:
- Validates the input (`question`, `answer`, and optional context fields)
- Calls the **OpenAI API** with safety rails and deterministic settings
- Returns **two high-quality, role-specific follow-up questions**
- Handles errors and ensures strict JSON formatting

---

## ⚙️ Tech Stack
| Component | Purpose |
|------------|----------|
| **FastAPI** | Lightweight async web framework |
| **Pydantic v2** | Data validation & schema enforcement |
| **OpenAI SDK v1** | Completion API integration |
| **pytest + pytest-asyncio** | Unit and integration testing |
| **Uvicorn** | ASGI server |

---

## 🧱 Project Structure
app/
 ├── main.py          # Entry point
 ├── api.py           # FastAPI route
 ├── models.py        # Request/Response schemas
 ├── generator.py     # OpenAI prompt + normalization
 └── openai_client.py # API client wrapper
tests/
 ├── test_api.py
 └── test_generator.py

## 🚀 Quick Start
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# add your OpenAI key inside .env

uvicorn app.main:app --reload
# → http://127.0.0.1:8000/docs

## 💡 Example Usage
curl -sS -X POST "http://127.0.0.1:8000/interview/generate-followups" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Tell me about a time you improved reliability.",
    "answer": "I introduced health checks, SLO-based alerts, and canary releases."
  }' | jq

{
  "result": "success",
  "message": "Follow-up questions generated.",
  "data": {
    "followups": [
      {"question": "Which SLOs guided the change?", "rationale": "Connects decision-making to reliability targets."},
      {"question": "How did you mitigate rollout risk?", "rationale": "Probes safety, testing strategy, and risk control."}
    ]
  }
}
