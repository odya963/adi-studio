"""Video generation.

Two routes:
1. Local renderer (always available): turns a scene list into a real
   vertical MP4 with animated gradient scenes and large captions,
   using ffmpeg. No API key, no cost.
2. Muse Video (Meta) provider slot: if you have access to a Muse Video
   endpoint, set MUSE_VIDEO_API_URL and MUSE_VIDEO_API_KEY and the app
   will POST the prompt there and return its response. Without those
   variables the feature reports itself as not connected instead of
   pretending to generate.
"""

from __future__ import annotations

import json
import os
import subprocess
import textwrap
import urllib.request
import uuid
from pathlib import Path

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "data" / "videos"


def muse_video_status() -> dict:
    return {
        "provider": "muse-video-meta",
        "connected": bool(
            os.environ.get("MUSE_VIDEO_API_URL")
            and os.environ.get("MUSE_VIDEO_API_KEY")
        ),
    }


def muse_video_generate(prompt: str) -> dict:
    status = muse_video_status()
    if not status["connected"]:
        return {
            **status,
            "error": "Muse Video is not connected. Set MUSE_VIDEO_API_URL "
            "and MUSE_VIDEO_API_KEY, or use the local renderer.",
        }
    payload = json.dumps({"prompt": prompt}).encode("utf-8")
    request = urllib.request.Request(
        os.environ["MUSE_VIDEO_API_URL"],
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {os.environ['MUSE_VIDEO_API_KEY']}",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=300) as response:
        return {**status, "result": json.loads(response.read().decode("utf-8"))}


def _escape_drawtext(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace(":", "\\:")
        .replace("'", "\\'")
        .replace("%", "\\%")
    )


def render_local_video(title: str, scenes: list[str], seconds_per_scene: int = 4) -> Path:
    """Render a 720x1280 MP4: one animated scene per caption line."""
    if not scenes:
        scenes = [title]
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUTPUT_DIR / f"video-{uuid.uuid4().hex[:10]}.mp4"
    inputs: list[str] = []
    filters: list[str] = []
    palette = ["0x0b1026", "0x1a0b2e", "0x06231c", "0x2e1503", "0x23060f"]
    for i, scene in enumerate(scenes):
        color = palette[i % len(palette)]
        inputs += [
            "-f", "lavfi",
            "-i", f"color=c={color}:s=720x1280:r=1:d=1",
        ]
        wrapped = "\n".join(textwrap.wrap(scene, width=22)) or scene
        filters.append(
            f"[{i}:v]zoompan=z='min(zoom+0.0015,1.18)':d={seconds_per_scene * 30}"
            f":s=720x1280:fps=30,"
            f"drawtext=text='{_escape_drawtext(wrapped)}':fontsize=54"
            f":fontcolor=white:borderw=2:bordercolor=black"
            f":x=(w-text_w)/2:y=(h-text_h)/2[v{i}]"
        )
    concat_inputs = "".join(f"[v{i}]" for i in range(len(scenes)))
    filters.append(f"{concat_inputs}concat=n={len(scenes)}:v=1:a=0[out]")
    cmd = (
        ["ffmpeg", "-y"]
        + inputs
        + [
            "-filter_complex", ";".join(filters),
            "-map", "[out]",
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            str(out),
        ]
    )
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    return out
