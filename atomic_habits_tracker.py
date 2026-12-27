#!/usr/bin/env python3
"""
Atomic Habits 30-Day Positive Life Tracker (Bedah Buku Bertahap)
================================================================
Program CLI interaktif untuk mendampingi perjalanan 30 hari membedah buku
*Atomic Habits* karya James Clear secara bertahap (Tahap 1–5 / Bab 1–20)
dan langsung mempraktikkannya untuk hidup lebih positif.

Fitur utama:
- Setup Identitas Positif, Habit Stacking, & Aturan 2 Menit
- Misi & referensi Bab Buku Atomic Habits harian (Hari 1 - Hari 30)
- Check-in harian (status selesai, skor mood 1-5, catatan syukur)
- Deteksi otomatis aturan "Never Miss Twice"
- Visualisasi grid progres 30 hari, streak, dan statistik mood
"""

from __future__ import annotations

import json
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Any

DEFAULT_DATA_FILE = Path(__file__).parent / "atomic_habits_data.json"

DAILY_MISSIONS: dict[int, dict[str, str]] = {
    1: {
        "fase": "Tahap 1: The Fundamentals (Hari 1-3)",
        "bab": "Bab 2: How Your Habits Shape Your Identity",
        "judul": "Mulai dari Identitas, Bukan Target",
        "prinsip": "Identity-Based Habits",
        "aksi": "Tulis kalimat identitas positifmu: 'Saya adalah orang yang...'",
    },
    2: {
        "fase": "Tahap 1: The Fundamentals (Hari 1-3)",
        "bab": "Bab 1: The Surprising Power of Atomic Habits",
        "judul": "Kekuatan 1% Lebih Baik Setiap Hari",
        "prinsip": "1% Better Every Day & Plateau of Latent Potential",
        "aksi": "Lakukan 1 tindakan kecil yang 1% lebih positif hari ini (mis. senyum di cermin 10 detik).",
    },
    3: {
        "fase": "Tahap 1: The Fundamentals (Hari 1-3)",
        "bab": "Bab 3 & 4: The Habit Loop & Habit Scorecard",
        "judul": "4 Langkah Kebiasaan & Audit Kebiasaan",
        "prinsip": "Cue -> Craving -> Response -> Reward",
        "aksi": "Catat 5 kebiasaan pagimu dan beri tanda (+), (-), atau (=) tanpa menghakimi.",
    },
    4: {
        "fase": "Tahap 2: Hukum ke-1 - Make It Obvious (Hari 4-7)",
        "bab": "Bab 5: The Best Way to Start a New Habit",
        "judul": "Niat Implementasi",
        "prinsip": "Implementation Intention",
        "aksi": "Tulis jadwal spesifik: 'Saya akan [PERILAKU] pada [WAKTU] di [LOKASI].'",
    },
    5: {
        "fase": "Tahap 2: Hukum ke-1 - Make It Obvious (Hari 4-7)",
        "bab": "Bab 5: Habit Stacking",
        "judul": "Menumpuk Kebiasaan",
        "prinsip": "Habit Stacking",
        "aksi": "Pasangkan kebiasaan baru dengan kebiasaan lama: 'Setelah [LAMA], saya akan [BARU].'",
    },
    6: {
        "fase": "Tahap 2: Hukum ke-1 - Make It Obvious (Hari 4-7)",
        "bab": "Bab 6: Environment Often Matters More",
        "judul": "Desain Lingkungan",
        "prinsip": "Environment Design (Make It Obvious)",
        "aksi": "Ubah posisi 1 benda di ruanganmu agar pemicu kebiasaan positif langsung terlihat.",
    },
    7: {
        "fase": "Tahap 2: Hukum ke-1 - Make It Obvious (Hari 4-7)",
        "bab": "Bab 7: The Secret to Self-Control",
        "judul": "Evaluasi Tahap 1-2 & Putus Pemicu Negatif",
        "prinsip": "Make It Invisible",
        "aksi": "Matikan notifikasi dari 1 aplikasi yang paling sering menurunkan mood-mu.",
    },
    8: {
        "fase": "Tahap 3: Hukum ke-2 - Make It Attractive (Hari 8-14)",
        "bab": "Bab 8: How to Make a Habit Irresistible",
        "judul": "Menggabungkan Godaan",
        "prinsip": "Temptation Bundling",
        "aksi": "Gabungkan 1 kebiasaan positif dengan 1 hal yang sangat kamu nikmati.",
    },
    9: {
        "fase": "Tahap 3: Hukum ke-2 - Make It Attractive (Hari 8-14)",
        "bab": "Bab 10: Reprogramming Your Mind",
        "judul": "Ubah 'Harus' Menjadi 'Bisa/Berhak'",
        "prinsip": "Mindset Reframing",
        "aksi": "Tangkap 1 keluhan 'Aku harus...' dan ubah menjadi 'Aku bersyukur bisa...'",
    },
    10: {
        "fase": "Tahap 3: Hukum ke-2 - Make It Attractive (Hari 8-14)",
        "bab": "Bab 9: The Role of Family and Friends",
        "judul": "Kekuatan Lingkungan Sosial",
        "prinsip": "Join a Culture",
        "aksi": "Hubungi 1 teman yang membawa energi positif atau ikuti 1 komunitas suportif.",
    },
    11: {
        "fase": "Tahap 3: Hukum ke-2 - Make It Attractive (Hari 8-14)",
        "bab": "Bab 10: Motivation Ritual",
        "judul": "Menciptakan Ritual Motivasi",
        "prinsip": "Motivation Ritual",
        "aksi": "Pilih 1 lagu atau tarikan napas sebagai 'tombol mulai' aktivitas positifmu.",
    },
    12: {
        "fase": "Tahap 3: Hukum ke-2 - Make It Attractive (Hari 8-14)",
        "bab": "Bab 10: Underlying Motives",
        "judul": "Pahami Akar Keinginan",
        "prinsip": "Underlying Motives",
        "aksi": "Saat muncul dorongan kebiasaan negatif, tanya: 'Sebenarnya aku butuh apa sekarang?'",
    },
    13: {
        "fase": "Tahap 3: Hukum ke-2 - Make It Attractive (Hari 8-14)",
        "bab": "Bab 10: Make It Unattractive",
        "judul": "Jadikan Kebiasaan Negatif Tidak Menarik",
        "prinsip": "Make It Unattractive",
        "aksi": "Tulis 2 dampak buruk nyata dari 1 kebiasaan yang ingin kamu kurangi.",
    },
    14: {
        "fase": "Tahap 3: Hukum ke-2 - Make It Attractive (Hari 8-14)",
        "bab": "Refleksi Paruh Waktu (Bab 1-10)",
        "judul": "Evaluasi Tahap 3",
        "prinsip": "Mid-Point Awareness",
        "aksi": "Beri apresiasi pada diri sendiri atas 14 hari perjalanan bedah buku sejauh ini.",
    },
    15: {
        "fase": "Tahap 4: Hukum ke-3 - Make It Easy (Hari 15-21)",
        "bab": "Bab 11: Walk Slowly, but Never Backward",
        "judul": "Gerakan vs Tindakan",
        "prinsip": "Motion vs Action",
        "aksi": "Berhenti merencanakan, lakukan 1 tindakan nyata sekarang dalam 60 detik.",
    },
    16: {
        "fase": "Tahap 4: Hukum ke-3 - Make It Easy (Hari 15-21)",
        "bab": "Bab 13: The Two-Minute Rule",
        "judul": "Aturan 2 Menit",
        "prinsip": "The Two-Minute Rule",
        "aksi": "Perkecil kebiasaan positifmu menjadi versi yang selesai dalam <= 2 menit.",
    },
    17: {
        "fase": "Tahap 4: Hukum ke-3 - Make It Easy (Hari 15-21)",
        "bab": "Bab 12: The Law of Least Effort",
        "judul": "Kurangi Gesekan",
        "prinsip": "Reduce Friction",
        "aksi": "Hilangkan 1 langkah penghambat dari kebiasaan positif andalanmu.",
    },
    18: {
        "fase": "Tahap 4: Hukum ke-3 - Make It Easy (Hari 15-21)",
        "bab": "Bab 14: Make It Difficult",
        "judul": "Tambah Gesekan untuk Kebiasaan Negatif",
        "prinsip": "Increase Friction (Make It Difficult)",
        "aksi": "Tambah minimal 2 langkah ekstra untuk mengakses 1 kebiasaan yang menguras energi.",
    },
    19: {
        "fase": "Tahap 4: Hukum ke-3 - Make It Easy (Hari 15-21)",
        "bab": "Bab 13: Decisive Moments",
        "judul": "Kuasai Momen Penentu",
        "prinsip": "Decisive Moments",
        "aksi": "Identifikasi 1 titik persimpangan harian dan tentukan pilihan positifnya.",
    },
    20: {
        "fase": "Tahap 4: Hukum ke-3 - Make It Easy (Hari 15-21)",
        "bab": "Bab 14: Commitment Device",
        "judul": "Otomatiskan dengan Teknologi",
        "prinsip": "Commitment Device",
        "aksi": "Aktifkan 1 fitur otomatisasi (alarm syukur, mode tidur HP, atau batas aplikasi).",
    },
    21: {
        "fase": "Tahap 4: Hukum ke-3 - Make It Easy (Hari 15-21)",
        "bab": "Refleksi Hukum ke-3 (Bab 11-14)",
        "judul": "Evaluasi Tahap 4",
        "prinsip": "Frequency Over Time",
        "aksi": "Catat 1 kebiasaan yang sekarang terasa jauh lebih ringan dibanding Hari 1.",
    },
    22: {
        "fase": "Tahap 5: Hukum ke-4 - Make It Satisfying & Taktik Lanjutan (Hari 22-30)",
        "bab": "Bab 15: The Cardinal Rule of Behavior Change",
        "judul": "Beri Hadiah Instan",
        "prinsip": "Immediate Reward",
        "aksi": "Tambahkan selebrasi kecil langsung setelah menyelesaikan kebiasaan positifmu.",
    },
    23: {
        "fase": "Tahap 5: Hukum ke-4 - Make It Satisfying & Taktik Lanjutan (Hari 22-30)",
        "bab": "Bab 16: How to Stick with Good Habits Every Day",
        "judul": "Jangan Putus Rantai",
        "prinsip": "Habit Tracking",
        "aksi": "Tandai progres hari ini di tracker dan nikmati kepuasan visualnya.",
    },
    24: {
        "fase": "Tahap 5: Hukum ke-4 - Make It Satisfying & Taktik Lanjutan (Hari 22-30)",
        "bab": "Bab 16: Never Miss Twice",
        "judul": "Jangan Pernah Melewatkan Dua Kali",
        "prinsip": "Never Miss Twice",
        "aksi": "Jika kemarin terlewat, langsung lakukan versi 2 menit hari ini agar rantai pulih.",
    },
    25: {
        "fase": "Tahap 5: Hukum ke-4 - Make It Satisfying & Taktik Lanjutan (Hari 22-30)",
        "bab": "Bab 17: Accountability Partner",
        "judul": "Mitra Akuntabilitas",
        "prinsip": "Accountability Partner",
        "aksi": "Kirim pesan ke 1 teman terpercaya untuk berbagi progres minggu ini.",
    },
    26: {
        "fase": "Tahap 5: Hukum ke-4 - Make It Satisfying & Taktik Lanjutan (Hari 22-30)",
        "bab": "Bab 19: The Goldilocks Rule",
        "judul": "Aturan Goldilocks",
        "prinsip": "The Goldilocks Rule",
        "aksi": "Tingkatkan sedikit (~4%) tantangan pada kebiasaan yang sudah terasa terlalu mudah.",
    },
    27: {
        "fase": "Tahap 5: Hukum ke-4 - Make It Satisfying & Taktik Lanjutan (Hari 22-30)",
        "bab": "Bab 19: Falling in Love with Boredom",
        "judul": "Jatuh Cinta pada Kebosanan",
        "prinsip": "Showing Up When Bored",
        "aksi": "Tetap jalankan kebiasaanmu hari ini meski mood sedang datar.",
    },
    28: {
        "fase": "Tahap 5: Hukum ke-4 - Make It Satisfying & Taktik Lanjutan (Hari 22-30)",
        "bab": "Bab 20: The Downside of Creating Good Habits",
        "judul": "Kekuatan Refleksi & Tinjauan",
        "prinsip": "Review & Reflection",
        "aksi": "Tulis 3 hal positif yang berubah dalam dirimu sejak Hari 1.",
    },
    29: {
        "fase": "Tahap 5: Hukum ke-4 - Make It Satisfying & Taktik Lanjutan (Hari 22-30)",
        "bab": "Sintesis Sistem Kebiasaan (Bab 1-20)",
        "judul": "Efek Domino ke Area Hidup Lain",
        "prinsip": "Keystone Habits",
        "aksi": "Amati 1 dampak positif tak terduga yang muncul di area hidupmu yang lain.",
    },
    30: {
        "fase": "Tahap 5: Hukum ke-4 - Make It Satisfying & Taktik Lanjutan (Hari 22-30)",
        "bab": "Penutup Bedah Buku Atomic Habits",
        "judul": "Perayaan & Sistem Baru",
        "prinsip": "Continuous Improvement",
        "aksi": "Rayakan 30 hari bedah buku dan pilih 1 kebiasaan baru untuk bulan depan!",
    },
}


def load_data(data_file: Path = DEFAULT_DATA_FILE) -> dict[str, Any]:
    """Memuat data progres dari file JSON, atau membuat struktur awal jika belum ada."""
    if data_file.exists():
        with data_file.open("r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "profile": {
            "identitas": "",
            "habit_stack": "",
            "two_minute_version": "",
            "start_date": date.today().isoformat(),
        },
        "logs": {},
    }


def save_data(data: dict[str, Any], data_file: Path = DEFAULT_DATA_FILE) -> None:
    """Menyimpan data progres ke file JSON."""
    with data_file.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_current_day_number(start_date_str: str, today: date | None = None) -> int:
    """Menghitung hari ke-berapa (1..30) berdasarkan tanggal mulai."""
    ref_today = today or date.today()
    start = datetime.strptime(start_date_str, "%Y-%m-%d").date()
    delta = (ref_today - start).days + 1
    if delta < 1:
        return 1
    return min(delta, 30)


def calculate_stats(data: dict[str, Any], current_day: int) -> dict[str, Any]:
    """Menghitung statistik konsistensi, streak, dan rata-rata mood."""
    logs: dict[str, dict[str, Any]] = data.get("logs", {})
    completed_days = 0
    moods: list[int] = []

    for d in range(1, 31):
        entry = logs.get(str(d))
        if entry:
            if entry.get("done"):
                completed_days += 1
            if isinstance(entry.get("mood"), int):
                moods.append(entry["mood"])

    streak = 0
    check_day = current_day
    if str(check_day) not in logs:
        check_day -= 1
    while check_day >= 1:
        entry = logs.get(str(check_day))
        if entry and entry.get("done"):
            streak += 1
            check_day -= 1
        else:
            break

    avg_mood = round(sum(moods) / len(moods), 2) if moods else 0.0
    rate = round((completed_days / current_day) * 100, 1) if current_day > 0 else 0.0

    missed_yesterday = False
    if current_day > 1:
        y_entry = logs.get(str(current_day - 1))
        t_entry = logs.get(str(current_day))
        if (not y_entry or not y_entry.get("done")) and (not t_entry or not t_entry.get("done")):
            missed_yesterday = True

    return {
        "completed_days": completed_days,
        "current_day": current_day,
        "streak": streak,
        "consistency_rate": rate,
        "avg_mood": avg_mood,
        "missed_yesterday": missed_yesterday,
    }


def render_progress_grid(data: dict[str, Any], current_day: int) -> str:
    """Membuat tampilan grid visual 30 hari (6 kolom x 5 baris)."""
    logs = data.get("logs", {})
    lines: list[str] = []
    lines.append("Peta Progres 30 Hari:")
    lines.append("Legenda: [✓] Selesai  [✗] Terlewat  [•] Hari Ini  [ ] Mendatang")
    lines.append("-" * 54)

    for row in range(5):
        cells = []
        for col in range(1, 7):
            day_num = row * 6 + col
            entry = logs.get(str(day_num))
            if entry and entry.get("done"):
                mark = "✓"
            elif entry and not entry.get("done"):
                mark = "✗"
            elif day_num < current_day:
                mark = "✗"
            elif day_num == current_day:
                mark = "•"
            else:
                mark = " "
            cells.append(f"H{day_num:02d}[{mark}]")
        lines.append("  ".join(cells))
    lines.append("-" * 54)
    return "\n".join(lines)


def setup_profile(data: dict[str, Any], data_file: Path = DEFAULT_DATA_FILE) -> None:
    """Mengatur identitas positif, habit stacking, dan aturan 2 menit."""
    print("\n=== SETUP IDENTITAS & HABIT STACKING ===")
    profile = data["profile"]

    print("1. Identitas Positif (Contoh: 'Saya adalah orang yang tenang dan bersyukur')")
    identitas = input(f"   Saat ini [{profile['identitas'] or '-'}]: ").strip()
    if identitas:
        profile["identitas"] = identitas

    print("2. Habit Stacking (Contoh: 'Setelah menyeduh kopi, saya akan menulis 1 hal syukur')")
    stack = input(f"   Saat ini [{profile['habit_stack'] or '-'}]: ").strip()
    if stack:
        profile["habit_stack"] = stack

    print("3. Aturan 2 Menit (Versi terkecil < 2 menit)")
    two_min = input(f"   Saat ini [{profile['two_minute_version'] or '-'}]: ").strip()
    if two_min:
        profile["two_minute_version"] = two_min

    save_data(data, data_file)
    print("\n[✓] Profil Atomic Habits berhasil disimpan!")


def show_mission(day_num: int) -> None:
    """Menampilkan misi, bab buku, dan prinsip Atomic Habits untuk hari tertentu."""
    m = DAILY_MISSIONS[day_num]
    print(f"\n=== BEDAH BUKU HARI {day_num}/30: {m['judul']} ===")
    print(f"Tahap   : {m['fase']}")
    print(f"Bab Buku: {m['bab']}")
    print(f"Prinsip : {m['prinsip']}")
    print(f"Aksi 2m : {m['aksi']}")


def check_in_day(data: dict[str, Any], day_num: int, data_file: Path = DEFAULT_DATA_FILE) -> None:
    """Melakukan check-in harian untuk hari tertentu."""
    show_mission(day_num)
    stats = calculate_stats(data, day_num)

    if stats["missed_yesterday"]:
        print("\n[!] PENGINGAT NEVER MISS TWICE:")
        print("    Kemarin sempat terlewat. Nggak apa-apa! Lakukan versi 2 menit hari ini")
        print("    agar rantai kebiasaan positifmu tidak putus dua kali berturut-turut.")

    ans = input("\nApakah kamu sudah melakukan kebiasaan positif / aksi 2 menit hari ini? (y/n): ").strip().lower()
    done = ans in ("y", "ya", "yes")

    while True:
        mood_raw = input("Skor energi & kepositifan hari ini (1=rendah .. 5=sangat positif): ").strip()
        if mood_raw in ("1", "2", "3", "4", "5"):
            mood = int(mood_raw)
            break
        print("Masukkan angka 1 sampai 5.")

    note = input("Catatan syukur / refleksi singkat hari ini: ").strip()

    data["logs"][str(day_num)] = {
        "done": done,
        "mood": mood,
        "note": note,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
    }
    save_data(data, data_file)

    if done:
        print("\n[★] Mantap! Satu suara lagi diberikan untuk identitas positifmu!")
        if data["profile"].get("identitas"):
            print(f"    Identitas: \"{data['profile']['identitas']}\"")
    else:
        print("\n[i] Tercatat. Besok terapkan Aturan 2 Menit dan 'Never Miss Twice'!")


def show_dashboard(data: dict[str, Any], current_day: int) -> None:
    """Menampilkan ringkasan profil, progres grid, dan statistik."""
    profile = data["profile"]
    stats = calculate_stats(data, current_day)

    print("\n" + "=" * 54)
    print("  BEDAH BUKU ATOMIC HABITS: 30 HARI HIDUP POSITIF")
    print("=" * 54)
    print(f"Tanggal Mulai : {profile['start_date']} (Hari ke-{current_day} dari 30)")
    print(f"Identitas     : {profile['identitas'] or '(Belum diatur)'}")
    print(f"Habit Stack   : {profile['habit_stack'] or '(Belum diatur)'}")
    print(f"Versi 2 Menit : {profile['two_minute_version'] or '(Belum diatur)'}")
    print()
    print(render_progress_grid(data, current_day))
    print(
        f"Selesai: {stats['completed_days']}/{current_day} hari ({stats['consistency_rate']}%) | "
        f"Streak: {stats['streak']} hari | Rata-rata Mood: {stats['avg_mood']}/5.0"
    )


def main() -> None:
    data = load_data()

    if len(sys.argv) > 1 and sys.argv[1] == "--status":
        current_day = get_current_day_number(data["profile"]["start_date"])
        show_dashboard(data, current_day)
        show_mission(current_day)
        return

    if not data["profile"].get("identitas"):
        print("Selamat datang di Seri Bedah Buku Atomic Habits (30 Hari)!")
        print("Mari atur identitas positif pertamamu terlebih dahulu.")
        setup_profile(data)

    while True:
        current_day = get_current_day_number(data["profile"]["start_date"])
        show_dashboard(data, current_day)
        print("\nMenu:")
        print("  1. Check-in Hari Ini (Hari ke-" + str(current_day) + ")")
        print("  2. Lihat Misi & Bab Buku Hari Ini")
        print("  3. Check-in Hari Tertentu (1-30)")
        print("  4. Ubah Profil Identitas & Habit Stacking")
        print("  5. Reset Tantangan (Mulai dari Hari 1 hari ini)")
        print("  0. Keluar")

        choice = input("\nPilih menu [0-5]: ").strip()
        if choice == "1":
            check_in_day(data, current_day)
        elif choice == "2":
            show_mission(current_day)
            input("\nTekan Enter untuk kembali ke menu...")
        elif choice == "3":
            raw_d = input("Masukkan nomor hari (1-30): ").strip()
            if raw_d.isdigit() and 1 <= int(raw_d) <= 30:
                check_in_day(data, int(raw_d))
            else:
                print("Nomor hari tidak valid.")
        elif choice == "4":
            setup_profile(data)
        elif choice == "5":
            confirm = input("Yakin ingin mereset semua progres 30 hari? (ketik 'RESET'): ").strip()
            if confirm == "RESET":
                data = {
                    "profile": {
                        "identitas": data["profile"].get("identitas", ""),
                        "habit_stack": data["profile"].get("habit_stack", ""),
                        "two_minute_version": data["profile"].get("two_minute_version", ""),
                        "start_date": date.today().isoformat(),
                    },
                    "logs": {},
                }
                save_data(data)
                print("[✓] Tantangan berhasil direset ke Hari 1.")
        elif choice == "0":
            print("Tetap konsisten 1% setiap hari. Sampai jumpa besok!")
            break
        else:
            print("Pilihan tidak dikenal, silakan pilih 0-5.")


if __name__ == "__main__":
    main()
