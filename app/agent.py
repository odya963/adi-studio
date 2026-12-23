"""The AI agent: provider routing, memory, skills, and video plans.

Extensible by design:
- Add a model provider: drop a class with .name/.available/.chat()
  into app/providers/ and register it in PROVIDERS below.
- Add a skill: drop a Markdown file into skills/ (created at runtime).
- Add a tool: add a function and expose it in server.py routes.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from .providers.claude import ClaudeProvider
from .providers.offline import OfflineProvider
from .providers.openai_compat import OpenAICompatProvider

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SKILLS_DIR = ROOT / "skills"
MEMORY_FILE = DATA_DIR / "memory.json"

SYSTEM_PROMPT = (
    "أنت وكيل ذكاء اصطناعي عربي يساعد صانع فيديوهات. أجب باختصار وعمليًا، "
    "وابنِ خطط فيديو قابلة للتنفيذ: عناوين، خطّاف، مشاهد موقوتة، سرد، "
    "نص على الشاشة، وملاحظات مونتاج وموسيقى. لا تخترع أرقامًا؛ "
    "علّم أي معلومة ناقصة [تحقق]."
)

PROVIDERS = [ClaudeProvider(), OpenAICompatProvider(), OfflineProvider()]


def provider_status() -> list[dict]:
    return [{"name": p.name, "available": p.available} for p in PROVIDERS]


def pick_provider(name: str | None = None):
    if name:
        for provider in PROVIDERS:
            if provider.name == name and provider.available:
                return provider
    for provider in PROVIDERS:
        if provider.available:
            return provider
    return PROVIDERS[-1]


def load_memory() -> dict:
    if MEMORY_FILE.exists():
        try:
            return json.loads(MEMORY_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return {"notes": [], "log": []}


def save_memory(memory: dict) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    MEMORY_FILE.write_text(
        json.dumps(memory, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def list_skills() -> list[str]:
    if not SKILLS_DIR.exists():
        return []
    return sorted(p.stem for p in SKILLS_DIR.glob("*.md"))


def read_skills() -> str:
    if not SKILLS_DIR.exists():
        return ""
    return "\n\n".join(
        f"### مهارة: {p.stem}\n{p.read_text(encoding='utf-8')}"
        for p in sorted(SKILLS_DIR.glob("*.md"))
    )


def learn_skill(name: str, body: str) -> str:
    SKILLS_DIR.mkdir(parents=True, exist_ok=True)
    slug = "-".join(name.strip().split()) or "skill"
    (SKILLS_DIR / f"{slug}.md").write_text(f"# {name}\n\n{body}\n", encoding="utf-8")
    return slug


def chat(question: str, provider_name: str | None = None) -> dict:
    provider = pick_provider(provider_name)
    memory = load_memory()
    notes = "\n".join(f"- {n['text']}" for n in memory["notes"])
    system = SYSTEM_PROMPT
    if read_skills():
        system += f"\n\nمهاراتك المتعلمة:\n{read_skills()}"
    if notes:
        system += f"\n\nملاحظات محفوظة:\n{notes}"
    reply = provider.chat(system, [{"role": "user", "content": question}])
    memory["log"].append(
        {
            "q": question,
            "a": reply,
            "provider": provider.name,
            "at": datetime.now(timezone.utc).isoformat(),
        }
    )
    save_memory(memory)
    return {"provider": provider.name, "reply": reply}


def video_plan(idea: str, provider_name: str | None = None) -> dict:
    prompt = (
        f"ابنِ خطة فيديو قصير عمودي من هذه الفكرة: {idea}\n"
        "أعد JSON فقط بهذا الشكل: "
        '{"title": "...", "hook": "...", "scenes": ["مشهد 1", "مشهد 2"], '
        '"description": "...", "hashtags": ["#..."]}'
    )
    result = chat(prompt, provider_name)
    plan = None
    try:
        start = result["reply"].index("{")
        end = result["reply"].rindex("}") + 1
        plan = json.loads(result["reply"][start:end])
    except (ValueError, json.JSONDecodeError):
        plan = {
            "title": idea,
            "hook": idea,
            "scenes": [idea],
            "description": result["reply"],
            "hashtags": [],
        }
    return {"provider": result["provider"], "plan": plan}
