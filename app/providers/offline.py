"""Offline fallback so the app always runs, even with no API keys.

It cannot think like a model; it builds structured video plans and
explains how to connect Claude or another provider.
"""

from __future__ import annotations


class OfflineProvider:
    name = "offline"
    available = True

    def chat(self, system: str, messages: list[dict]) -> str:
        last = messages[-1]["content"] if messages else ""
        return (
            "أنا شغال بالوضع المحلي دون مفتاح نموذج. "
            "اربط كلاود بمتغير ANTHROPIC_API_KEY أو أي نموذج متوافق "
            "بمتغيرات AI_API_KEY وAI_BASE_URL وAI_MODEL حتى أجاوب بذكاء كامل.\n"
            f"طلبك وصلني: {last}"
        )
