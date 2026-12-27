#!/usr/bin/env python3
"""
3D Video Renderer (Three.js + Headless Chrome + Edge-TTS + FFmpeg)
==================================================================
Merender adegan 3D Three.js (`scene_3d.html`) menjadi video MP4 vertikal
1080x1920 (9:16) dengan voice over tokoh wanita Indonesia (`id-ID-GadisNeural`).
"""

from __future__ import annotations

import functools
import http.server
import socketserver
import subprocess
import tempfile
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE_DIR = Path(__file__).parent
VIDEOS_DIR = BASE_DIR / "videos"
FPS = 15
DURATION_SEC = 21  # 7 slide x 3 detik
VOICE_NAME = "id-ID-GadisNeural"


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        pass


def generate_female_voiceover(text: str, out_mp3: Path) -> None:
    """Menghasilkan audio voiceover wanita berbahasa Indonesia via edge-tts."""
    subprocess.run(
        [
            "edge-tts",
            "--voice",
            VOICE_NAME,
            "--rate=+15%",
            "--text",
            text,
            "--write-media",
            str(out_mp3),
        ],
        check=True,
    )


def render_3d_mp4(
    out_name: str = "hari_01_animasi_3d.mp4",
    vo_text: str | None = None,
) -> Path:
    VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    out_mp4 = VIDEOS_DIR / out_name

    script_vo = vo_text or (
        "Hari satu Bedah Buku Atomic Habits! Resolusi hidup positif sering gagal "
        "karena kamu fokus ke target, bukan identitasmu. Di Bab dua, James Clear bilang "
        "setiap aksi kecil adalah suara untuk siapa dirimu. Tugasmu hari ini: tulis satu "
        "kalimat identitas dalam dua menit. Simpan, ketik SIAP, dan follow untuk Hari kedua!"
    )

    with tempfile.TemporaryDirectory() as tmpdir:
        vo_mp3 = Path(tmpdir) / "vo.mp3"
        generate_female_voiceover(script_vo, vo_mp3)

        handler = functools.partial(QuietHandler, directory=str(BASE_DIR))
        with socketserver.TCPServer(("127.0.0.1", 0), handler) as httpd:
            port = httpd.server_address[1]
            threading.Thread(target=httpd.serve_forever, daemon=True).start()

            cmd = [
                "ffmpeg",
                "-y",
                "-f",
                "image2pipe",
                "-vcodec",
                "mjpeg",
                "-r",
                str(FPS),
                "-i",
                "-",
                "-i",
                str(vo_mp3),
                "-filter:a",
                "atempo=1.20,apad",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-preset",
                "fast",
                "-crf",
                "20",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-t",
                str(DURATION_SEC),
                str(out_mp4),
            ]
            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
            assert proc.stdin is not None

            total_frames = FPS * DURATION_SEC
            with sync_playwright() as p:
                browser = p.chromium.launch(
                    executable_path="/usr/bin/google-chrome",
                    headless=True,
                    args=[
                        "--use-gl=angle",
                        "--use-angle=swiftshader",
                        "--enable-webgl",
                        "--ignore-gpu-blocklist",
                        "--no-sandbox",
                    ],
                )
                page = browser.new_page(viewport={"width": 1080, "height": 1920})
                page.add_init_script("window.__HEADLESS_RENDER__ = true;")
                page.goto(f"http://127.0.0.1:{port}/scene_3d.html", wait_until="networkidle")
                page.wait_for_function("typeof window.renderAtTime === 'function'")

                for i in range(total_frames):
                    t = i / FPS
                    page.evaluate(f"window.renderAtTime({t:.6f})")
                    jpg_bytes = page.screenshot(type="jpeg", quality=92)
                    proc.stdin.write(jpg_bytes)

                browser.close()

            proc.stdin.close()
            stderr = proc.stderr.read() if proc.stderr else b""
            proc.wait()
            httpd.shutdown()

            if proc.returncode != 0:
                raise RuntimeError(f"FFmpeg error: {stderr.decode('utf-8', errors='replace')}")

    return out_mp4


if __name__ == "__main__":
    out = render_3d_mp4()
    print(f"[✓] Video animasi 3D + voice over wanita selesai dirender: {out}")
