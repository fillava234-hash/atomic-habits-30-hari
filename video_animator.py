#!/usr/bin/env python3
"""
Animated Carousel / Reels Video Generator (1080x1920, 9:16, 30fps)
===================================================================
Menghasilkan video animasi vertikal siap-posting (MP4) untuk seri 30 Hari
Bedah Buku Atomic Habits (James Clear) menggunakan Pillow + FFmpeg.

Fitur visual & animasi:
- Resolusi Full HD Vertikal 1080x1920 (TikTok / IG Reels / YouTube Shorts)
- 7 Slide animasi dengan transisi ease-out cubic (fade + slide-up)
- Latar gradasi editorial gelap + partikel cahaya bergerak
- Progress bar seri 7-slide + badge "HARI XX/30"
- Audio chime/pad lembut otomatis via FFmpeg

Penggunaan:
  python3 video_animator.py --day 1
"""

from __future__ import annotations

import argparse
import math
import subprocess
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from atomic_habits_tracker import DAILY_MISSIONS
from daily_producer import parse_script_sections

WIDTH = 1080
HEIGHT = 1920
FPS = 30
SECONDS_PER_SLIDE = 4.0

BASE_DIR = Path(__file__).parent
VIDEOS_DIR = BASE_DIR / "videos"

FONT_BOLD_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
FONT_REG_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]


def load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - pow(1.0 - t, 3)


def lerp_color(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def make_gradient_bg() -> Image.Image:
    """Membuat latar gradasi vertikal editorial gelap sekali untuk dipakai ulang."""
    img = Image.new("RGB", (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(img)
    top = (10, 15, 32)
    mid = (18, 28, 56)
    bot = (12, 19, 38)
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        if ratio < 0.5:
            col = lerp_color(top, mid, ratio * 2)
        else:
            col = lerp_color(mid, bot, (ratio - 0.5) * 2)
        draw.line([(0, y), (WIDTH, y)], fill=col)
    return img


def build_slides(day_num: int) -> list[dict[str, str]]:
    """Menyusun 7 slide konten untuk hari tertentu."""
    m = DAILY_MISSIONS[day_num]
    sections = parse_script_sections()
    sec = sections.get(day_num, {})
    aksi = sec.get("aksi", m["aksi"])
    next_day = day_num + 1 if day_num < 30 else 30

    return [
        {
            "tag": "SLIDE 1 • HOOK STOP-SCROLL",
            "title": m["judul"],
            "body": sec.get("hook", "Fokus pada siapa dirimu, bukan sekadar target."),
            "accent": "Geser untuk membedah bukunya ->",
            "color": "#F5B041",
        },
        {
            "tag": "SLIDE 2 • MASALAH UMUM",
            "title": "Kenapa Sering Gagal Konsisten?",
            "body": "Bukan karena kamu malas atau kurang niat. Kebanyakan orang gagal karena sistem kebiasaannya belum dibangun dengan benar.",
            "accent": "Ini solusi dari James Clear ->",
            "color": "#E74C3C",
        },
        {
            "tag": f"SLIDE 3 • {m['bab'].upper()}",
            "title": m["prinsip"],
            "body": sec.get("narasi", m["aksi"]),
            "accent": f"Tahap: {m['fase']}",
            "color": "#5DADE2",
        },
        {
            "tag": "SLIDE 4 • POLA PIKIR (ATM)",
            "title": "Salah vs Benar",
            "body": f"SALAH: Menunggu mood & motivasi tinggi.\n\nBENAR: Terapkan {m['prinsip']} dalam langkah kecil setiap hari.",
            "accent": "Kecil tapi konsisten = 37x lebih baik",
            "color": "#2ECC71",
        },
        {
            "tag": "SLIDE 5 • AKSI MIKRO 2 MENIT",
            "title": f"Tugas Hari {day_num}",
            "body": aksi,
            "accent": "Lakukan sekarang dalam < 2 menit!",
            "color": "#F5B041",
        },
        {
            "tag": "SLIDE 6 • SAVEABLE CHEAT SHEET",
            "title": "Simpan Ringkasan Ini",
            "body": f"1. Prinsip: {m['prinsip']}\n2. Mulai dari versi 2 menit\n3. Aturan Emas: Never Miss Twice",
            "accent": "Tap Save biar nggak lupa!",
            "color": "#AF7AC5",
        },
        {
            "tag": "SLIDE 7 • IKUT TANTANGAN 30 HARI",
            "title": "Siap Hari Ini?",
            "body": f"Ketik 'SIAP' di komentar jika kamu praktik hari ini!\n\nFollow agar tidak ketinggalan Hari {next_day}/30 besok pukul 08.00 WIB.",
            "accent": "#AtomicHabits  #BedahBuku  #30HariPositif",
            "color": "#2ECC71",
        },
    ]


def hex_to_rgb(hx: str) -> tuple[int, int, int]:
    hx = hx.lstrip("#")
    return tuple(int(hx[i : i + 2], 16) for i in (0, 2, 4))


def draw_wrapped_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    x: int,
    y: int,
    max_chars: int,
    fill: tuple[int, int, int],
    line_spacing: int = 16,
) -> int:
    """Menggambar teks multi-baris dengan word-wrap dan mengembalikan posisi Y akhir."""
    cur_y = y
    for paragraph in text.split("\n"):
        if not paragraph.strip():
            cur_y += line_spacing + 24
            continue
        lines = textwrap.wrap(paragraph, width=max_chars)
        for line in lines:
            draw.text((x, cur_y), line, font=font, fill=fill)
            bbox = draw.textbbox((x, cur_y), line, font=font)
            cur_y += (bbox[3] - bbox[1]) + line_spacing
    return cur_y


def render_video(day_num: int) -> Path:
    VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    out_mp4 = VIDEOS_DIR / f"hari_{day_num:02d}_animasi.mp4"

    slides = build_slides(day_num)
    total_slides = len(slides)
    frames_per_slide = int(FPS * SECONDS_PER_SLIDE)
    total_frames = total_slides * frames_per_slide

    bg_base = make_gradient_bg()
    font_badge = load_font(FONT_BOLD_CANDIDATES, 32)
    font_tag = load_font(FONT_BOLD_CANDIDATES, 30)
    font_title = load_font(FONT_BOLD_CANDIDATES, 64)
    font_body = load_font(FONT_REG_CANDIDATES, 42)
    font_accent = load_font(FONT_BOLD_CANDIDATES, 34)
    font_footer = load_font(FONT_REG_CANDIDATES, 28)

    duration_sec = total_slides * SECONDS_PER_SLIDE

    # Pipe raw RGB frames + generate soft ambient audio pad in FFmpeg
    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "rawvideo",
        "-vcodec",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{WIDTH}x{HEIGHT}",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-f",
        "lavfi",
        "-i",
        f"sine=frequency=220:duration={duration_sec}:sample_rate=44100,volume=0.05",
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
        "128k",
        "-shortest",
        str(out_mp4),
    ]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    for frame_idx in range(total_frames):
        slide_idx = frame_idx // frames_per_slide
        local_frame = frame_idx % frames_per_slide
        slide = slides[slide_idx]
        accent_rgb = hex_to_rgb(slide["color"])

        # Progress animasi masuk (0.6 detik pertama) & keluar (0.3 detik terakhir)
        enter_t = ease_out_cubic(local_frame / (FPS * 0.6))
        global_t = frame_idx / total_frames

        frame = bg_base.copy()
        draw = ImageDraw.Draw(frame)

        # Partikel cahaya ambient bergerak halus
        orb_x = int(WIDTH * 0.5 + math.sin(global_t * math.pi * 4) * 260)
        orb_y = int(HEIGHT * 0.35 + math.cos(global_t * math.pi * 3) * 140)
        draw.ellipse(
            [(orb_x - 220, orb_y - 220), (orb_x + 220, orb_y + 220)],
            outline=(35, 55, 95),
            width=3,
        )

        # Top Progress Bar (7 segmen)
        bar_y = 90
        seg_gap = 12
        seg_w = (WIDTH - 160 - seg_gap * (total_slides - 1)) // total_slides
        for i in range(total_slides):
            sx = 80 + i * (seg_w + seg_gap)
            draw.rounded_rectangle([(sx, bar_y), (sx + seg_w, bar_y + 10)], radius=5, fill=(45, 58, 90))
            if i < slide_idx:
                draw.rounded_rectangle([(sx, bar_y), (sx + seg_w, bar_y + 10)], radius=5, fill=accent_rgb)
            elif i == slide_idx:
                fill_w = max(10, int(seg_w * (local_frame / frames_per_slide)))
                draw.rounded_rectangle([(sx, bar_y), (sx + fill_w, bar_y + 10)], radius=5, fill=accent_rgb)

        # Header Badge
        draw.rounded_rectangle([(80, 140), (760, 210)], radius=20, fill=(26, 38, 70), outline=accent_rgb, width=2)
        draw.text((110, 156), f"HARI {day_num:02d}/30  •  BEDAH ATOMIC HABITS", font=font_badge, fill=(245, 247, 250))

        # Animasi slide-up kartu utama
        y_offset = int((1.0 - enter_t) * 90)
        card_top = 310 + y_offset
        card_bot = 1540 + y_offset

        # Kartu utama editorial
        draw.rounded_rectangle(
            [(70, card_top), (WIDTH - 70, card_bot)],
            radius=40,
            fill=(20, 30, 58),
            outline=(55, 75, 120),
            width=3,
        )
        # Garis aksen vertikal kiri kartu
        draw.rounded_rectangle(
            [(70, card_top + 60), (86, card_top + 240)],
            radius=8,
            fill=accent_rgb,
        )

        # Tag Slide
        draw.text((125, card_top + 70), slide["tag"], font=font_tag, fill=accent_rgb)

        # Judul Slide
        next_y = draw_wrapped_text(
            draw,
            slide["title"],
            font_title,
            125,
            card_top + 145,
            max_chars=22,
            fill=(255, 255, 255),
            line_spacing=18,
        )

        # Garis pemisah tipis
        sep_y = next_y + 30
        draw.line([(125, sep_y), (WIDTH - 125, sep_y)], fill=(55, 75, 120), width=3)

        # Isi / Body
        draw_wrapped_text(
            draw,
            slide["body"],
            font_body,
            125,
            sep_y + 55,
            max_chars=34,
            fill=(220, 228, 242),
            line_spacing=22,
        )

        # Kotak CTA / Accent bawah di dalam kartu
        cta_y = card_bot - 165
        draw.rounded_rectangle(
            [(120, cta_y), (WIDTH - 120, cta_y + 100)],
            radius=24,
            fill=(28, 42, 78),
            outline=accent_rgb,
            width=2,
        )
        draw.text((155, cta_y + 30), slide["accent"], font=font_accent, fill=accent_rgb)

        # Footer branding
        draw.text(
            (80, 1780),
            "Seri 30 Hari Hidup Lebih Positif  •  James Clear",
            font=font_footer,
            fill=(140, 155, 185),
        )

        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    stderr = proc.stderr.read() if proc.stderr else b""
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg error: {stderr.decode('utf-8', errors='replace')}")

    return out_mp4


def main() -> None:
    parser = argparse.ArgumentParser(description="Render video animasi vertikal 9:16 untuk Bedah Buku Atomic Habits.")
    parser.add_argument("--day", type=int, default=1, help="Nomor hari (1-30)")
    args = parser.parse_args()
    if not 1 <= args.day <= 30:
        raise SystemExit("Nomor hari harus antara 1 dan 30.")
    out = render_video(args.day)
    print(f"[✓] Video animasi Hari {args.day} selesai dirender: {out}")


if __name__ == "__main__":
    main()
