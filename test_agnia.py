"""Tes cepat bagian Agnia. Jalankan dari folder the_last_broadcast:  python test_agnia.py

"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))



import builtins
import contextlib
import io

from data.game_data import (ROOMS, ITEMS, PUZZLES, CONNECTIONS, HINTS,
                            START_ROOM, GOAL_ROOM, ENDING_TEXT)
from game.player import Player
import main


def test_data():
    assert len(ROOMS) == 6 and len(ITEMS) == 5 and len(PUZZLES) == 3
    assert START_ROOM in ROOMS and GOAL_ROOM in ROOMS

    for rid, room in ROOMS.items():
        assert room["requires"] is None or room["requires"] in ITEMS, rid
        assert all(i in ITEMS for i in room["items"]), rid
        assert room["puzzle"] is None or PUZZLES[room["puzzle"]]["room"] == rid, rid

    for pid, p in PUZZLES.items():
        assert p["room"] in ROOMS, pid
        assert p["needs_item"] in ITEMS, pid
        assert p["reward"] is None or p["reward"] in ITEMS, pid
        assert 1 <= p["answer"] <= len(p["options"]), pid

    for a, b in CONNECTIONS:
        assert a in ROOMS and b in ROOMS, (a, b)

    # setiap item muncul tepat sekali: di ruangan atau sebagai hadiah puzzle
    sumber = [i for r in ROOMS.values() for i in r["items"]]
    sumber += [p["reward"] for p in PUZZLES.values() if p["reward"]]
    assert sorted(sumber) == sorted(ITEMS), sumber

    # kunci jawaban sesuai Tahap 1
    assert PUZZLES["p1_frequency"]["options"][1] == "102.4 MHz"
    assert PUZZLES["p2_employee"]["options"][0] == "001"
    assert len(HINTS) >= 1


def test_player():
    p = Player()
    assert p.current_room == "reception" and not p.has_item("archive_key")

    ok, pesan = p.collect_item("archive_key", ROOMS, ITEMS)
    assert ok and "Archive Key" in pesan and p.has_item("archive_key")

    ok, pesan = p.collect_item("archive_key", ROOMS, ITEMS)
    assert not ok and "sudah diambil" in pesan          # ambil dua kali

    ok, _ = p.collect_item("old_cassette", ROOMS, ITEMS)
    assert not ok                                       # bukan di ruangan ini

    ok, _ = p.collect_item("", ROOMS, ITEMS)
    assert not ok                                       # argumen kosong

    ok, teks = p.inspect_room(ROOMS, ITEMS)
    assert ok and "Reception" in teks and "Archive Key" not in teks.split("Barang")[-1]

    p.current_room = "control_room"
    _, teks = p.inspect_room(ROOMS, ITEMS)
    assert "bisa dipakai" in teks                       # ada puzzle belum selesai
    p.puzzles_solved.append("p1_frequency")
    _, teks = p.inspect_room(ROOMS, ITEMS)
    assert "bisa dipakai" not in teks

    assert p.show_inventory(ITEMS)[0] and "Archive Key" in p.show_inventory(ITEMS)[1]
    assert Player().show_inventory(ITEMS) == (True, "Inventaris kosong.")


def test_parse():
    assert main.parse_command("")[0] is False
    assert main.parse_command("   ")[0] is False
    assert main.parse_command("dance")[0] is False
    assert main.parse_command("go")[0] is False
    assert main.parse_command("take")[0] is False
    assert main.parse_command("LOOK") == (True, "look", "")
    assert main.parse_command("go Main Studio") == (True, "go", "main_studio")
    assert main.parse_command("go Manager's Office") == (True, "go", "managers_office")
    assert main.parse_command("take Archive Key") == (True, "take", "archive_key")
    assert main.validate_room_id("archive_room", ROOMS)[0] is True
    assert main.validate_room_id("kamar_tidur", ROOMS)[0] is False


# ---------- tes glue di main.py (bagian menu) ----------

class _FakePuzzles:
    """Pengganti game/puzzles.py supaya tes tidak bergantung pada file Siti."""
    JAWABAN = {"p1_frequency": 2, "p2_employee": 1,
               "p3_final": (["102.4", "001"], 1)}

    def can_attempt(self, pid, player):
        ok = PUZZLES[pid]["needs_item"] in player.inventory
        return (ok, "" if ok else "Kamu belum punya item yang dibutuhkan.")

    def check_answer(self, pid, jawaban):
        return jawaban == self.JAWABAN[pid]

    def solve_puzzle(self, pid, player):
        player.puzzles_solved.append(pid)
        if PUZZLES[pid]["reward"]:
            player.inventory.append(PUZZLES[pid]["reward"])


def _jalankan(fungsi, *masukan):
    """Jalankan fungsi dengan input() palsu. Kembalikan (hasil, teks_cetak)."""
    antrean = iter(masukan)
    asli = builtins.input
    builtins.input = lambda prompt="": next(antrean)
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            hasil = fungsi()
    finally:
        builtins.input = asli
    return hasil, buf.getvalue()


def test_ask_choice():
    hasil, out = _jalankan(lambda: main.ask_choice(["a", "b", "c"]),
                           "", "abc", "9", "0", "2")
    assert hasil == 2
    assert "Input kosong" in out and "angka saja" in out and "antara 1 dan 3" in out
    hasil, _ = _jalankan(lambda: main.ask_choice(["a", "b"], allow_cancel=True), "0")
    assert hasil == 0
    # angka Unicode seperti "\u00b2" tidak boleh membuat program crash
    hasil, out = _jalankan(lambda: main.ask_choice(["a", "b", "c"]), "\u00b2", "3")
    assert hasil == 3 and "angka saja" in out


def test_run_puzzle():
    fake = _FakePuzzles()

    # tanpa item: ditolak
    p = Player()
    hasil, out = _jalankan(lambda: main.run_puzzle("p1_frequency", p, fake, PUZZLES))
    assert hasil is False and "belum punya item" in out

    # p1: salah dulu (1), lalu benar (2)
    p = Player()
    p.inventory.append("old_cassette")
    hasil, out = _jalankan(lambda: main.run_puzzle("p1_frequency", p, fake, PUZZLES),
                           "1", "2")
    assert hasil is True and "Jawaban salah" in out
    assert "frequency_note" in p.inventory and "p1_frequency" in p.puzzles_solved
    assert "17 Agustus 1998" in out

    # batal
    p = Player()
    p.inventory.append("old_cassette")
    hasil, out = _jalankan(lambda: main.run_puzzle("p1_frequency", p, fake, PUZZLES), "0")
    assert hasil is False and "menutup puzzle" in out
    assert "p1_frequency" not in p.puzzles_solved

    # p2: benar langsung, dokumen rahasia tampil
    p = Player()
    p.inventory.append("employee_id")
    hasil, out = _jalankan(lambda: main.run_puzzle("p2_employee", p, fake, PUZZLES), "1")
    assert hasil is True and "dokumen rahasia" in out and "master_key" in p.inventory

    # p3: dua input + konfirmasi. Pertama pilih NO (2), lalu YES (1)
    p = Player()
    p.inventory.append("frequency_note")
    hasil, out = _jalankan(lambda: main.run_puzzle("p3_final", p, fake, PUZZLES),
                           "102.4", "001", "2", "102.4", "001", "1")
    assert hasil is True and "Jawaban salah" in out and "p3_final" in p.puzzles_solved

    # p3: batal lewat teks
    p = Player()
    p.inventory.append("frequency_note")
    hasil, _ = _jalankan(lambda: main.run_puzzle("p3_final", p, fake, PUZZLES), "batal")
    assert hasil is False


class _FakeGraph:
    def __init__(self):
        self.adj = {r: [] for r in ROOMS}
        for a, b in CONNECTIONS:
            self.adj[a].append(b)
            self.adj[b].append(a)

    def get_neighbors(self, room_id):
        return self.adj[room_id]


def test_map_dan_ending():
    ok, teks = main.format_map(_FakeGraph(), ROOMS, "reception", [])
    assert ok and "Kamu di: Reception" in teks
    assert "* Reception -> Main Studio, Control Room" in teks
    assert "Archive Room [terkunci]" in teks          # Main Studio -> Archive Room terkunci
    ok, teks = main.format_map(_FakeGraph(), ROOMS, "reception", ["archive_key"])
    assert "Archive Room [terkunci]" not in teks

    assert "YOU ESCAPED!" in ENDING_TEXT and "ADRIAN" in ENDING_TEXT
    _, out = _jalankan(main.print_ending)
    assert "MYSTERY SOLVED" in out


if __name__ == "__main__":
    test_data()
    test_player()
    test_parse()
    test_ask_choice()
    test_run_puzzle()
    test_map_dan_ending()
    print("Semua tes bagian Agnia lulus.")
