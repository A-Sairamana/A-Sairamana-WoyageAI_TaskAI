"""
Business logic for turning an interview Q&A into 1–3 follow-up questions.

Guardrails:
- Keep follow-ups concise (<= 20 words).
- Neutral, professional tone; avoid sensitive or discriminatory topics.
- Echo user's language when possible (we don't translate the input).
- Always produce strict JSON that we can parse and validate.
"""

import json
from typing import List

from app.models import GenerateFollowupsRequest, FollowupItem, FollowupsData
from app.openai_client import chat_json
from app.utils import dedupe_preserve_order, truncate


SYSTEM_PROMPT = """
You are an expert technical interviewer. Given a question and the candidate's answer,
produce 1–2 concise follow-up questions, each with a brief rationale.

Rules:
- Be specific to the provided answer — probe gaps, metrics, decisions, trade-offs.
- Neutral, professional tone. Do not ask about age, family, nationality, health, or other protected traits.
- Keep each question ≤ 20 words. Keep the rationale ≤ 240 characters.
- Use the same language as the input.
- Return only strict JSON in this exact schema:

{
  "followups": [
    {"question": "<q1>", "rationale": "<r1>"},
    {"question": "<q2>", "rationale": "<r2>"}
  ]
}
""".strip()


def _build_user_prompt(p: GenerateFollowupsRequest) -> str:
    # Compact user prompt to control token usage. We don't include raw huge answers unbounded.
    role_line = f"Role: {p.role}" if p.role else "Role: (unspecified)"
    itype_line = (
        "Interview type(s): " + ", ".join(p.interview_type or [])
        if p.interview_type
        else "Interview type(s): (unspecified)"
    )

    # Truncate very long inputs defensively; keep core signal.
    question = truncate(p.question, 800)
    answer = truncate(p.answer, 2400)

    return (
        f"{role_line}\n{itype_line}\n"
        f"Interviewer question:\n{question}\n\n"
        f"Candidate answer:\n{answer}\n"
        "Return JSON only."
    )


def _normalize_items(items: List[dict]) -> List[FollowupItem]:
    # Defensive normalization: strip whitespace, enforce limits, dedupe by question text.
    cleaned: List[FollowupItem] = []
    questions_seen = set()

    for i in items:
        q = truncate(str(i.get("question", "")).strip(), 200)
        r = truncate(str(i.get("rationale", "")).strip(), 240)
        if len(q) < 3 or len(r) < 3:
            continue
        key = q.lower()
        if key in questions_seen:
            continue
        questions_seen.add(key)
        cleaned.append(FollowupItem(question=q, rationale=r))

    # Keep between 1 and 2.
    return cleaned[:2]


async def generate_followups(payload: GenerateFollowupsRequest) -> FollowupsData:
    user_prompt = _build_user_prompt(payload)
    raw = await chat_json(system=SYSTEM_PROMPT, user=user_prompt, temperature=0.3, max_tokens=380)

    # The model is instructed to return JSON. Still, we parse defensively.
    try:
        obj = json.loads(raw["content"])
    except json.JSONDecodeError as exc:
        # If the model drifts, fail gracefully with a clear cause.
        raise ValueError("Model returned non-JSON output") from exc

    items = obj.get("followups") or []
    normalized = _normalize_items(items)

    if not normalized:
        # Provide a clear, deterministic failure; API layer will render 500.
        raise ValueError("No valid follow-up questions produced")
    
    if len(normalized) != 2:
        # Deterministic failure if the model drifted.
        raise ValueError(f"Expected exactly 2 follow-ups, got {len(normalized)}")

    return FollowupsData(followups=normalized)
