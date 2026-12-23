#!/usr/bin/env python3
"""Adi Studio — AI agent + Claude + video generation web app.

Run:  python3 server.py            (http://localhost:8000)
Env:  ANTHROPIC_API_KEY / CLAUDE_MODEL
      AI_API_KEY / AI_BASE_URL / AI_MODEL
      MUSE_VIDEO_API_URL / MUSE_VIDEO_API_KEY
      PORT (default 8000)
No third-party dependencies: Python 3.10+ standard library + ffmpeg
(ffmpeg only for the local video renderer).
"""

from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from app import agent, video

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", 0))
        if not length:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def do_GET(self) -> None:  # noqa: N802
        if self.path in {"/", "/index.html"}:
            page = (STATIC / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.end_headers()
            self.wfile.write(page)
        elif self.path == "/api/status":
            self._send_json(
                {
                    "providers": agent.provider_status(),
                    "muse_video": video.muse_video_status(),
                    "skills": agent.list_skills(),
                }
            )
        elif self.path.startswith("/videos/"):
            file = video.OUTPUT_DIR / Path(self.path).name
            if file.exists():
                data = file.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "video/mp4")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            else:
                self._send_json({"error": "not found"}, 404)
        else:
            self._send_json({"error": "not found"}, 404)

    def do_POST(self) -> None:  # noqa: N802
        try:
            payload = self._read_json()
            if self.path == "/api/chat":
                self._send_json(
                    agent.chat(payload["message"], payload.get("provider"))
                )
            elif self.path == "/api/video-plan":
                self._send_json(
                    agent.video_plan(payload["idea"], payload.get("provider"))
                )
            elif self.path == "/api/video-render":
                path = video.render_local_video(
                    payload.get("title", "فيديو"),
                    payload.get("scenes", []),
                    int(payload.get("seconds_per_scene", 4)),
                )
                self._send_json({"url": f"/videos/{path.name}"})
            elif self.path == "/api/muse-video":
                self._send_json(video.muse_video_generate(payload["prompt"]))
            elif self.path == "/api/learn":
                slug = agent.learn_skill(payload["name"], payload["body"])
                self._send_json({"skill": slug})
            elif self.path == "/api/remember":
                memory = agent.load_memory()
                memory["notes"].append({"text": payload["text"]})
                agent.save_memory(memory)
                self._send_json({"ok": True})
            else:
                self._send_json({"error": "not found"}, 404)
        except Exception as exc:  # surface errors to the UI, never crash
            self._send_json({"error": str(exc)}, 500)

    def log_message(self, *args) -> None:
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    print(f"Adi Studio running at http://localhost:{port}")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
