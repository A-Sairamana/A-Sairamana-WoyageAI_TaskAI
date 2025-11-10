"""
Unit tests for generator logic (prompting + normalization).
We stub out the OpenAI client to return deterministic JSON.
"""

import json
import pytest
from app.models import GenerateFollowupsRequest
import app.generator as generator


class DummyOK:
    def __init__(self, content):
        self.content = content


@pytest.mark.asyncio
async def test_generate_followups_normalizes(monkeypatch):
    # Arrange: fake OpenAI JSON output with duplicates and long text
    fake_output = {
        "followups": [
            {"question": "How did you measure success?", "rationale": "Seeks concrete impact."},
            {"question": "How did you measure success?", "rationale": "Duplicate to test dedupe."},
            {"question": "What trade-offs did you consider?", "rationale": "Explores decision process."},
        ]
    }

    async def fake_chat_json(system, user, temperature, max_tokens):
        return {"content": json.dumps(fake_output)}

    monkeypatch.setattr(generator, "chat_json", fake_chat_json)

    # Act
    payload = GenerateFollowupsRequest(
        question="Describe a scaling challenge you solved.",
        answer="We sharded by tenant and added write-ahead logging…",
        role="SDE",
        interview_type=["System Design"],
    )
    data = await generator.generate_followups(payload)

    # Assert
    assert len(data.followups) == 2
    qs = [f.question for f in data.followups]
    assert "How did you measure success?" in qs
    assert "What trade-offs did you consider?" in qs
