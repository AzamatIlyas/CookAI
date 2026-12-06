"""Small async client for the OpenAI Responses API."""
import os

import httpx


async def complete(messages: list[dict], max_tokens: int = 500, response_format: dict | None = None) -> str | None:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.getenv("OPENAI_MODEL", "gpt-6-luna")
    payload = {
        "model": model,
        "input": messages,
        "max_output_tokens": max_tokens,
        "reasoning": {"effort": "low"},
    }
    if response_format:
        schema = response_format.get("json_schema", {})
        payload["text"] = {"format": {"type": "json_schema", **schema}}
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(
                f"{base_url}/responses",
                headers={"Authorization": f"Bearer {api_key}"},
                json=payload,
            )
            response.raise_for_status()
            output = response.json().get("output", [])
            text = "".join(
                part.get("text", "")
                for item in output
                if item.get("type") == "message"
                for part in item.get("content", [])
                if part.get("type") == "output_text"
            ).strip()
            return text or None
    except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError, AttributeError):
        return None
