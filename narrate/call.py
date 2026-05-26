"""OpenAI call wrapper. Returns a placeholder if the client is None."""
from openai import OpenAI

from infra.llm_client import get_model
from narrate.prompt import SYSTEM_PROMPT

PLACEHOLDER = "_[narrative skipped: OPENAI_API_KEY not set]_"


def narrate(client: OpenAI | None, user_prompt: str) -> str:
    if client is None:
        return PLACEHOLDER
    resp = client.chat.completions.create(
        model=get_model(),
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.3,
        max_tokens=200,
    )
    return resp.choices[0].message.content.strip()
