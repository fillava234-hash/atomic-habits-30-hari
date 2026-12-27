#!/usr/bin/env python3
"""
Daily Episode Producer (Setiap 24 Jam, Siap Pukul 08:00 WIB)
============================================================
Menghasilkan paket produksi harian siap-posting berbasis strategi Media Analyst:
- Hook & Struktur Carousel 7-Slide (ATM: Amati-Tiru-Modifikasi)
- Rekayasa Sinyal Algoritma (Share, Save, Swipe-Through, Comment Velocity)
- Naskah Voiceover/Reels Pendukung (45-60 detik)
- Strategi Posting Time (WIB) & SOP Mengelola Follower (Golden Hour)

Penggunaan:
  python3 daily_producer.py              # Produksi episode hari ini (WIB)
  python3 daily_producer.py --day 1      # Produksi episode hari tertentu (1-30)
  python3 daily_producer.py --all        # Produksi semua 30 episode sekaligus
  python3 daily_producer.py --daemon     # Jalankan scheduler 24 jam (siap 08:00 WIB)
"""

from __future__ import annotations

import argparse
import re
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from atomic_habits_tracker import DAILY_MISSIONS

WIB = timezone(timedelta(hours=7))
START_DATE_WIB = datetime(2026, 12, 28, 8, 0, 0, tzinfo=WIB).date()
BASE_DIR = Path(__file__).parent
SCRIPT_MD = BASE_DIR / "atomic_habits_30_hari_script.md"
EPISODES_DIR = BASE_DIR / "episodes"


def parse_script_sections(md_path: Path = SCRIPT_MD) -> dict[int, dict[str, str]]:
    """Mengekstrak Hook, Narasi, dan Aksi dari atomic_habits_30_hari_script.md."""
    text = md_path.read_text(encoding="utf-8")
    pattern = re.compile(
        r"### Hari (\d+) — ([^\n]+)\n"
        r"- \*\*Hook:\*\* ([^\n]+)\n"
        r"- \*\*Narasi:\*\* ([^\n]+)\n"
        r"- \*\*Aksi Hari Ini:\*\* ([^\n]+)",
        re.MULTILINE,
    )
    sections: dict[int, dict[str, str]] = {}
    for m in pattern.finditer(text):
        day = int(m.group(1))
        sections[day] = {
            "heading": m.group(2).strip(),
            "hook": m.group(3).strip(),
            "narasi": m.group(4).strip(),
            "aksi": m.group(5).strip(),
        }
    return sections


def get_target_day(now_wib: datetime | None = None) -> int:
    """Menentukan nomor hari (1..30) berdasarkan waktu WIB."""
    ref = (now_wib or datetime.now(WIB)).date()
    delta = (ref - START_DATE_WIB).days + 1
    if delta < 1:
        return 1
    return min(delta, 30)


def produce_episode(day_num: int, sections: dict[int, dict[str, str]]) -> Path:
    """Membuat file paket produksi harian berbasis Carousel & Media Analyst di episodes/."""
    EPISODES_DIR.mkdir(parents=True, exist_ok=True)
    mission = DAILY_MISSIONS[day_num]
    sec = sections.get(day_num, {})
    now_wib = datetime.now(WIB)
    target_date = START_DATE_WIB + timedelta(days=day_num - 1)

    hook = sec.get("hook", "")
    narasi = sec.get("narasi", "")
    aksi = sec.get("aksi", mission["aksi"])

    next_day = day_num + 1 if day_num < 30 else None
    next_teaser = (
        f"Besok di **Hari {next_day}/30**, kita bedah: *{DAILY_MISSIONS[next_day]['judul']}* ({DAILY_MISSIONS[next_day]['bab']})."
        if next_day
        else "Ini adalah episode penutup seri 30 Hari! Cek komentar untuk tantangan bulan berikutnya."
    )

    content = f"""# Paket Produksi Hari {day_num}/30 — {mission['judul']}

- **Target Tayang:** {target_date.isoformat()} pukul 08:00 WIB (Primary Drop)
- **Diproduksi pada:** {now_wib.strftime('%Y-%m-%d %H:%M:%S WIB')}
- **Tahap Bedah Buku:** {mission['fase']}
- **Referensi Buku:** {mission['bab']}
- **Prinsip Utama:** {mission['prinsip']}

---

## 1. Blueprint Carousel 7-Slide (Hook & Retensi Algoritma)
> *Standar ATM (Amati-Tiru-Modifikasi): maksimal 15–25 kata per slide, font tebal kontras tinggi, beri penanda `HARI {day_num:02d}/30` di pojok atas dan panah `Geser ->` di pojok kanan bawah.*

- **Slide 1 (Hook Stop-Scroll + Open Loop):**
  - *Visual:* Background gelap/editorial kontras tinggi, badge `HARI {day_num:02d}/30 • BEDAH ATOMIC HABITS`.
  - *Teks:* {hook}
- **Slide 2 (Agitasi / Pain Point Relatable):**
  - *Visual:* Ilustrasi sederhana / highlight kata kunci masalah harian.
  - *Teks:* Banyak orang gagal konsisten hidup positif bukan karena malas, tapi karena sistem kebiasaannya belum tepat. *(Geser untuk solusi dari James Clear ->)*
- **Slide 3 (Otoritas & Konsep Inti Buku):**
  - *Visual:* Mockup/ikon buku *Atomic Habits* + tag `{mission['bab']}`.
  - *Teks:* {narasi}
- **Slide 4 (Contoh Kontras: Salah vs Benar):**
  - *Visual:* Dua kotak berdampingan (Merah/Abu vs Hijau/Emas).
  - *Teks:* **Salah:** Mengandalkan niat & motivasi sesaat. | **Benar:** Terapkan prinsip **{mission['prinsip']}** secara konsisten.
- **Slide 5 (Aksi Mikro 2 Menit Hari Ini):**
  - *Visual:* Kotak checklist besar dengan ikon stopwatch `2 Menit`.
  - *Teks:* **Tugas Hari {day_num}:** {aksi}
- **Slide 6 (Saveable Cheat Sheet — Pemicu Save Algoritma):**
  - *Visual:* Kartu ringkasan rapi bergaya *notes* agar audiens *Save/Screenshot*.
  - *Teks:* **Rangkuman Hari {day_num}:** Prinsip *{mission['prinsip']}* ({mission['bab']}) -> Mulai dari 2 menit -> Jangan putus dua kali (*Never Miss Twice*).
- **Slide 7 (Triple CTA — Pemicu Follow, Repost & Comment):**
  - *Visual:* Foto profil/branding akun + tombol visual `Follow untuk Hari {day_num + 1 if day_num < 30 else 30}`.
  - *Teks:* **1) Comment:** Ketik `"SIAP"` jika kamu praktik hari ini! **2) Save & Repost** ke Story agar temanmu ikut bertumbuh. **3) Follow:** {next_teaser}

---

## 2. Naskah Repurpose Video Pendek (Reels / TikTok / Shorts — Malam 19:00 WIB)
- **Hook (0–5 detik):** {hook}
- **Narasi (5–45 detik):** {narasi}
- **CTA / Aksi 2 Menit (45–60 detik):** {aksi}

---

## 3. Caption Siap Posting (SEO & Engagement)
Hari {day_num}/30 **Bedah Buku *Atomic Habits* (James Clear)**!
Topik hari ini: **{mission['judul']}** ({mission['bab']}).

Aksi 2 menit hari ini:
{aksi}

Ketik **"SIAP"** di komentar kalau kamu ikut praktik hari ini, lalu **Save** slide ke-6 biar nggak lupa!
{next_teaser}

#AtomicHabits #BedahBuku #JamesClear #HidupPositif #SelfImprovement #KebiasaanBaik #30HariLebihPositif

---

## 4. Jadwal Posting & SOP Mengelola Follower (WIB)
- **07:55 WIB:** Final cek slide Carousel & caption (file sudah siap otomatis).
- **08:00 WIB (Primary Drop):** Upload Carousel ke Instagram / TikTok Photo Mode.
- **08:01 WIB (Pinned Comment):** Segera sematkan komentar:
  > *"Selamat datang di Hari {day_num}/30! Sudah siap praktik aksi 2 menit hari ini? Ketik 'SIAP' atau tulis komitmenmu di bawah — aku baca & balas satu per satu!"*
- **08:05–09:00 WIB (Golden Hour):** Balas setiap komentar dengan pertanyaan balik untuk menggandakan sinyal *Comment Velocity*.
- **12:00 WIB (Boost Siang):** Repost Carousel ke Instagram Story + tambah stiker *Poll* ("Sudah praktik Hari {day_num}? [Sudah / OTW]").
- **19:00 WIB (Repurpose Malam):** Upload versi video pendek (Reels/Shorts/TikTok) untuk menjangkau audiens *prime time* malam.
"""
    out_file = EPISODES_DIR / f"hari_{day_num:02d}.md"
    out_file.write_text(content, encoding="utf-8")
    return out_file


def run_daemon() -> None:
    """Loop scheduler 24 jam: memproduksi episode setiap pukul 07:55 WIB agar siap 08:00 WIB."""
    print("[daily_producer] Mode daemon aktif (produksi tiap 24 jam, target siap 08:00 WIB).")
    while True:
        now = datetime.now(WIB)
        target_run = now.replace(hour=7, minute=55, second=0, microsecond=0)
        if now >= target_run:
            target_run += timedelta(days=1)

        wait_seconds = (target_run - now).total_seconds()
        print(f"[daily_producer] Menunggu jadwal berikutnya: {target_run.strftime('%Y-%m-%d %H:%M:%S WIB')} ({int(wait_seconds)}s)")
        time.sleep(max(1, wait_seconds))

        sections = parse_script_sections()
        day_num = get_target_day(datetime.now(WIB))
        out = produce_episode(day_num, sections)
        print(f"[daily_producer] Selesai produksi Hari {day_num} -> {out}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Producer harian 24 jam Bedah Buku Atomic Habits.")
    parser.add_argument("--day", type=int, help="Nomor hari spesifik (1-30)")
    parser.add_argument("--all", action="store_true", help="Produksi semua 30 episode")
    parser.add_argument("--daemon", action="store_true", help="Jalankan terus-menerus tiap 24 jam (07:55 WIB)")
    args = parser.parse_args()

    sections = parse_script_sections()

    if args.daemon:
        run_daemon()
    elif args.all:
        for d in range(1, 31):
            produce_episode(d, sections)
        print(f"[✓] Berhasil memproduksi semua 30 episode di {EPISODES_DIR}")
    else:
        day_num = args.day if args.day else get_target_day()
        if not 1 <= day_num <= 30:
            raise SystemExit("Nomor hari harus antara 1 dan 30.")
        out = produce_episode(day_num, sections)
        print(f"[✓] Episode Hari {day_num} siap: {out}")


if __name__ == "__main__":
    main()
