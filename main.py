"""
CodeLens — FastAPI backend.

Endpoints:
  POST /api/analyse   — stream AI analysis of submitted code
  GET  /health        — liveness probe
"""

from __future__ import annotations

import os
from typing import AsyncIterator

import anthropic
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

app = FastAPI(title="CodeLens API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # tighten in production
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)

_client: anthropic.AsyncAnthropic | None = None


def get_client() -> anthropic.AsyncAnthropic:
    global _client
    if _client is None:
        key = os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            raise HTTPException(500, "ANTHROPIC_API_KEY is not set")
        _client = anthropic.AsyncAnthropic(api_key=key)
    return _client


# ------------------------------------------------------------------ #
#  Request / response models                                           #
# ------------------------------------------------------------------ #

class AnalyseRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=8000)
    language: str = Field(default="Python", max_length=40)
    mode: str = Field(default="explain")   # explain | complexity | bugs | quiz


SYSTEM_PROMPTS: dict[str, str] = {
    "explain": (
        "You are a patient programming tutor. "
        "Explain code clearly for an intermediate developer. "
        "Use numbered steps and plain English. Avoid unnecessary jargon."
    ),
    "complexity": (
        "You are an algorithms expert. "
        "Analyse time and space complexity with precision. "
        "Be concise and concrete."
    ),
    "bugs": (
        "You are a meticulous code reviewer. "
        "Always explain the root cause before showing the fix. "
        "Be specific about which lines are affected."
    ),
    "quiz": (
        "You are a CS tutor who creates targeted quizzes. "
        "Test both conceptual understanding and ability to trace execution."
    ),
}

USER_PROMPTS: dict[str, str] = {
    "explain": """\
Explain this {language} code step-by-step:

```{language_lower}
{code}
```

Structure:
**What it does** (1-2 sentences)
**Step-by-step breakdown** (numbered, plain English)
**Key concept** (the most important idea here)""",

    "complexity": """\
Analyse the time and space complexity of this {language} code:

```{language_lower}
{code}
```

Structure:
**Time complexity**: O(?) — why
**Space complexity**: O(?) — why
**Bottleneck**: most expensive operation
**Could it be faster?**: concrete suggestion or "already optimal\"""",

    "bugs": """\
Review this {language} code for bugs and edge cases:

```{language_lower}
{code}
```

Structure:
**Issues found** (bullet list with line references)
**Fixed code** (corrected version)
**What changed** (brief explanation per fix)""",

    "quiz": """\
Create a 3-question quiz about this {language} code:

```{language_lower}
{code}
```

Format exactly:
**Q1.** (question)
▶ Answer: (answer)

**Q2.** ...
▶ Answer: ...

**Q3.** ...
▶ Answer: ...""",
}


# ------------------------------------------------------------------ #
#  Routes                                                              #
# ------------------------------------------------------------------ #

@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


@app.post("/api/analyse")
async def analyse(req: AnalyseRequest) -> StreamingResponse:
    if req.mode not in USER_PROMPTS:
        raise HTTPException(400, f"Unknown mode '{req.mode}'")

    system = SYSTEM_PROMPTS[req.mode]
    prompt = USER_PROMPTS[req.mode].format(
        language=req.language,
        language_lower=req.language.lower(),
        code=req.code,
    )

    return StreamingResponse(
        _stream_response(system, prompt),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


async def _stream_response(system: str, prompt: str) -> AsyncIterator[str]:
    client = get_client()
    async with client.messages.stream(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=system,
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        async for chunk in stream.text_stream:
            yield f"data: {chunk}\n\n"
    yield "data: [DONE]\n\n"
