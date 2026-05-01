"""NVIDIA NIM client for kimi-k2-instruct legal document analysis."""
import json
import asyncio
from openai import AsyncOpenAI
from config import NVIDIA_API_KEY, NVIDIA_BASE_URL, NVIDIA_MODEL

_client = AsyncOpenAI(
    api_key=NVIDIA_API_KEY,
    base_url=NVIDIA_BASE_URL,
    timeout=300.0,  # 5-min hard timeout — NIM can stall silently
)

# NOTE: double-curly braces escape the JSON template inside .format()
_PROMPT = """Analyze this legal document. Reply with ONLY a valid JSON object — no markdown fences, no preamble:
{{
  "summary": "concise markdown summary of the document purpose and key terms",
  "entities": {{
    "parties": ["list of party names"],
    "dates": ["key dates mentioned"],
    "amounts": ["monetary amounts"],
    "jurisdictions": ["governing jurisdictions"]
  }},
  "clauses": {{
    "nda": false,
    "indemnity": false,
    "termination": false,
    "governing_law": "jurisdiction string or empty"
  }},
  "risks": [
    {{"type": "risk category", "description": "plain-English description", "severity": "low|medium|high"}}
  ]
}}

Document text (truncated to first 6000 chars):
{text}"""


async def analyze_document(text: str) -> dict:
    """Call kimi-k2-instruct and return parsed analysis dict + metadata."""
    truncated = text[:6000]
    messages = [
        {"role": "system", "content": "You are a senior legal analyst. Always respond with valid JSON only."},
        {"role": "user", "content": _PROMPT.format(text=truncated)},
    ]
    # IMPORTANT: never pass tool_choice="required" — kimi-k2 hangs indefinitely
    last_err: Exception | None = None
    for attempt in range(2):
        try:
            resp = await _client.chat.completions.create(
                model=NVIDIA_MODEL,
                messages=messages,
                temperature=0.1,
                max_tokens=2000,
            )
            raw = resp.choices[0].message.content.strip()
            # Strip accidental markdown fences
            if raw.startswith("```"):
                parts = raw.split("```")
                raw = parts[1].lstrip("json").strip() if len(parts) > 1 else raw
            data = json.loads(raw)
            tokens = resp.usage.total_tokens if resp.usage else None
            return {"data": data, "tokens": tokens, "model": NVIDIA_MODEL}
        except Exception as e:
            last_err = e
            if attempt == 0:
                await asyncio.sleep(60)  # NIM rate-limit backoff
    raise RuntimeError(f"LLM analysis failed after 2 attempts: {last_err}")
