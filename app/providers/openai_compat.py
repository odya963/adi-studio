"""Any OpenAI-compatible chat provider (OpenAI, Meta Llama endpoints, etc.)."""

from __future__ import annotations

import json
import os
import urllib.request


class OpenAICompatProvider:
    name = "openai-compatible"

    def __init__(self) -> None:
        self.api_key = os.environ.get("AI_API_KEY", "").strip()
        self.model = os.environ.get("AI_MODEL", "gpt-4o-mini")
        self.base_url = os.environ.get(
            "AI_BASE_URL", "https://api.openai.com/v1"
        ).rstrip("/")

    @property
    def available(self) -> bool:
        return bool(self.api_key)

    def chat(self, system: str, messages: list[dict]) -> str:
        if not self.available:
            raise RuntimeError("AI_API_KEY is not set")
        payload = json.dumps(
            {
                "model": self.model,
                "messages": [{"role": "system", "content": system}] + messages,
            }
        ).encode("utf-8")
        request = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=120) as response:
            data = json.loads(response.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"].strip()
