#!/usr/bin/env python3
"""
Daily Episode Producer (Setiap 24 Jam, Siap Pukul 08:00 WIB)
============================================================
Menghasilkan paket produksi harian siap-posting (Naskah Hook/Narasi/Aksi,
Caption Sosmed, Hashtags, & Checklist) untuk Seri 30 Hari Bedah Buku
Atomic Habits (James Clear).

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
    """Membuat file paket produksi harian siap-posting di folder episodes/."""
    EPISODES_DIR.mkdir(parents=True, exist_ok=True)
    mission = DAILY_MISSIONS[day_num]
    sec = sections.get(day_num, {})
    now_wib = datetime.now(WIB)
    target_date = START_DATE_WIB + timedelta(days=day_num - 1)

    hook = sec.get("hook", "")
    narasi = sec.get("narasi", "")
    aksi = sec.get("aksi", mission["aksi"])

    content = f"""# Paket Produksi Hari {day_num}/30 — {mission['judul']}

- **Target Tayang:** {target_date.isoformat()} pukul 08:00 WIB
- **Diproduksi pada:** {now_wib.strftime('%Y-%m-%d %H:%M:%S WIB')}
- **Tahap Bedah Buku:** {mission['fase']}
- **Referensi Buku:** {mission['bab']}
- **Prinsip Utama:** {mission['prinsip']}

---

## 1. Naskah Voiceover / Video (45–60 Detik)
- **Hook (0–5 detik):** {hook}
- **Narasi (5–45 detik):** {narasi}
- **CTA / Aksi 2 Menit (45–60 detik):** {aksi}

---

## 2. Caption Siap Posting (TikTok / Reels / Shorts)
Hari {day_num}/30 **Bedah Buku *Atomic Habits* (James Clear)**!
Topik hari ini: **{mission['judul']}** ({mission['bab']}).

Aksi 2 menit hari ini: {aksi}

Simpan & praktikkan hari ini—ingat aturan *Never Miss Twice*!

#AtomicHabits #BedahBuku #JamesClear #HidupPositif #SelfImprovement #KebiasaanBaik #30HariLebihPositif

---

## 3. Checklist Produksi (Target Selesai < 08:00 WIB)
- [x] Naskah & caption tergenerate otomatis (`daily_producer.py`)
- [ ] Rekam video / voiceover (45–60 detik)
- [ ] Upload & jadwalkan tayang pukul 08:00 WIB
- [ ] Centang progres di `atomic_habits_tracker.py` & Google Sheets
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
            out = produce_episode(d, sections)
        print(f"[✓] Berhasil memproduksi semua 30 episode di {EPISODES_DIR}")
    else:
        day_num = args.day if args.day else get_target_day()
        if not 1 <= day_num <= 30:
            raise SystemExit("Nomor hari harus antara 1 dan 30.")
        out = produce_episode(day_num, sections)
        print(f"[✓] Episode Hari {day_num} siap: {out}")


if __name__ == "__main__":
    main()
