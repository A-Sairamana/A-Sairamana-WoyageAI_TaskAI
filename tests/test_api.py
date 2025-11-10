from fastapi.testclient import TestClient
from app.main import app
import app.api as api  # module under test

from app.models import FollowupItem, FollowupsData

client = TestClient(app)

def test_happy_path(monkeypatch):
    async def fake_generate(_payload):
        return FollowupsData(
            followups=[
                FollowupItem(
                    question="Which SLOs guided the change?",
                    rationale="Connects decision to reliability targets."
                ),
                FollowupItem(
                    question="How did you mitigate rollout risk?",
                    rationale="Probes safety and testing strategy."
                )
            ]
        )


    # Patch the symbol used inside api.py
    monkeypatch.setattr(api, "generate_followups", fake_generate)

    payload = {
        "question": "Tell me about handling conflicting priorities.",
        "answer": "I triaged incidents vs. roadmap using impact and urgency.",
    }
    resp = client.post("/interview/generate-followups", json=payload)
    assert resp.status_code == 200
    body = resp.json()
    assert body["result"] == "success"
    assert "followups" in body["data"]
    assert isinstance(body["data"]["followups"], list)
    assert body["data"]["followups"][0]["question"]
