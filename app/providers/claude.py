"""Claude (Anthropic) provider.

Uses the Anthropic Messages API. The API key is read from the
ANTHROPIC_API_KEY environment variable and is never stored in the repo.
"""

from __future__ import annotations

import json
import os
import urllib.request


class ClaudeProvider:
    name = "claude"

    def __init__(self) -> None:
        self.api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
        self.model = os.environ.get("CLAUDE_MODEL", "claude-sonnet-4-5")
        self.base_url = os.environ.get(
            "ANTHROPIC_BASE_URL", "https://api.anthropic.com"
        ).rstrip("/")

    @property
    def available(self) -> bool:
        return bool(self.api_key)

    def chat(self, system: str, messages: list[dict]) -> str:
        if not self.available:
            raise RuntimeError("ANTHROPIC_API_KEY is not set")
        payload = json.dumps(
            {
                "model": self.model,
                "max_tokens": 2048,
                "system": system,
                "messages": messages,
            }
        ).encode("utf-8")
        request = urllib.request.Request(
            f"{self.base_url}/v1/messages",
            data=payload,
            headers={
                "Content-Type": "application/json",
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=120) as response:
            data = json.loads(response.read().decode("utf-8"))
        return "".join(
            block.get("text", "")
            for block in data.get("content", [])
            if block.get("type") == "text"
        ).strip()
