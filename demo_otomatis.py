"""Pemutar demo otomatis The Last Broadcast (untuk latihan atau cadangan saat presentasi).

Memainkan game dari awal sampai ending dengan input terskrip. Setiap input ditampilkan
seperti diketik di terminal.

  python demo_otomatis.py          berhenti di tiap langkah, tekan Enter untuk lanjut
  python demo_otomatis.py cepat    langsung jalan sampai selesai (tanpa jeda)
"""

import builtins
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import main

SKRIP = [
    "", "dance", "go", "go kamar tidur",                      # validasi input
    "look",
    "go archive_room",                                        # ditolak: tidak terhubung langsung
    "go main_studio",
    "go archive_room",                                        # ditolak: terkunci
    "map",
    "back",
    "take archive_key", "take archive_key", "inventory",      # ambil dua kali ditolak
    "go main_studio", "take old_cassette",
    "go archive_room", "take employee_id",
    "back", "back", "back",                                   # back ketiga: stack kosong
    "history",
    "hint",
    "go control_room", "use old_cassette", "1", "2",          # puzzle 1: salah lalu benar
    "go managers_office", "use employee_id", "1",             # puzzle 2
    "go transmission_room", "use frequency_note",
    "105.6", "001", "1",                                      # puzzle 3: frekuensi salah
    "102.4", "001", "1",                                      # puzzle 3: benar, ending
]

JEDA = "cepat" not in sys.argv[1:]
antrean = iter(enumerate(SKRIP, start=1))
input_asli = builtins.input


def input_demo(prompt=""):
    try:
        no, teks = next(antrean)
    except StopIteration:
        raise EOFError
    if JEDA:
        input_asli(f"\n[langkah {no}/{len(SKRIP)}, tekan Enter] ")
    print(f"{prompt}{teks}")
    return teks


if __name__ == "__main__":
    builtins.input = input_demo
    main.main()
