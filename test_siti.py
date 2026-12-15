"""Tes bagian Siti (linked list, stack, puzzles) + integrasi seluruh game dengan file asli.

Jalankan dari folder the_last_broadcast:  python test_siti.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from structures.linked_list import SinglyLinkedList
from structures.stack import Stack
from game.player import Player
from game import puzzles
from data.game_data import PUZZLES
import main
from test_agnia import _jalankan   # helper input palsu


def test_linked_list():
    ll = SinglyLinkedList()
    assert ll.is_empty() and ll.size == 0 and ll.to_list() == []
    assert ll.display_history() == "Belum ada riwayat kunjungan."
    for r in ["reception", "main_studio", "reception"]:
        ll.append_visit(r)
    assert ll.to_list() == ["reception", "main_studio", "reception"]
    assert ll.size == 3 and not ll.is_empty()
    assert "2. main_studio" in ll.display_history()
    assert "2. Main Studio" in ll.display_history({"main_studio": "Main Studio"})


def test_stack():
    s = Stack()
    assert s.is_empty() and s.pop() is None and s.peek() is None and s.size() == 0
    s.push(1)
    s.push(2)
    assert s.peek() == 2 and s.size() == 2          # peek tidak menghapus
    assert [s.pop(), s.pop(), s.pop()] == [2, 1, None]


def test_get_dan_can_attempt():
    assert puzzles.get_puzzle("p1_frequency") is PUZZLES["p1_frequency"]
    assert puzzles.get_puzzle("tidak_ada") is None

    p = Player()
    assert puzzles.can_attempt("tidak_ada", p) == (False, "Puzzle tidak dikenal.")

    ok, pesan = puzzles.can_attempt("p1_frequency", p)          # bukan di Control Room
    assert not ok and "Control Room" in pesan

    p.current_room = "control_room"
    ok, pesan = puzzles.can_attempt("p1_frequency", p)          # belum punya kaset
    assert not ok and "Old Cassette" in pesan

    p.inventory.append("old_cassette")
    assert puzzles.can_attempt("p1_frequency", p) == (True, "")

    p.puzzles_solved.append("p1_frequency")
    ok, pesan = puzzles.can_attempt("p1_frequency", p)
    assert not ok and "sudah selesai" in pesan


def test_check_answer():
    cek = puzzles.check_answer
    assert cek("p1_frequency", 2) and not cek("p1_frequency", 1)
    assert not cek("p1_frequency", "2") and not cek("p1_frequency", None)
    assert not cek("p1_frequency", True)
    assert cek("p2_employee", 1) and not cek("p2_employee", 2)
    assert not cek("tidak_ada", 1)

    assert cek("p3_final", (["102.4", "001"], 1))
    assert cek("p3_final", (["102.4 MHz", " 001 "], 1))         # ketikan wajar diterima
    assert cek("p3_final", (["102,4", "001"], 1))
    assert not cek("p3_final", (["105.6", "001"], 1))            # frekuensi salah
    assert not cek("p3_final", (["102.4", "1"], 1))              # ID harus 001
    assert not cek("p3_final", (["102.4", "001"], 2))            # memilih NO
    assert not cek("p3_final", (["102.4"], 1))                   # input kurang
    assert not cek("p3_final", 1) and not cek("p3_final", None)


def test_solve_puzzle():
    p = Player()
    ok, pesan = puzzles.solve_puzzle("p1_frequency", p)
    assert ok and "Frequency Note" in pesan
    assert p.has_item("frequency_note") and "p1_frequency" in p.puzzles_solved

    ok, _ = puzzles.solve_puzzle("p1_frequency", p)              # tidak dobel
    assert not ok and p.inventory.count("frequency_note") == 1

    assert puzzles.solve_puzzle("p2_employee", p)[0] and p.has_item("master_key")
    assert puzzles.solve_puzzle("p3_final", p)[0]               # tanpa hadiah
    assert len(p.inventory) == 2
    assert not puzzles.solve_puzzle("tidak_ada", p)[0]


def test_integrasi_alur_lengkap_asli():
    """Seluruh game dari Reception sampai ending, memakai file asli semua anggota."""
    main.puzzles = puzzles
    masukan = [
        "look", "take archive_key", "take archive_key",          # ambil dua kali ditolak
        "go archive_room",                                        # tidak terhubung
        "go Main Studio", "go archive_room",                      # terhubung, terkunci? punya kunci
        "back", "take old_cassette", "go archive_room", "take employee_id",
        "go control_room", "use old_cassette", "1", "2",          # salah dulu, lalu benar
        "inventory", "history", "map", "hint",
        "go managers_office", "use employee_id", "1",
        "go transmission_room", "use frequency_note",
        "105.6", "001", "1",                                      # frekuensi salah
        "102.4", "001", "2",                                      # pilih NO
        "102.4", "001", "1",                                      # benar
    ]
    _, out = _jalankan(main.main, *masukan)
    assert "Item sudah diambil" in out
    assert "tidak ada jalan langsung" in out
    assert out.count("Jawaban salah") == 3
    assert "Frequency Note didapat" in out
    assert "1. Reception" in out and "Main Studio" in out        # history dengan nama ruangan
    assert "Petunjuk:" in out and "Jalur ke Transmission Room" in out
    assert "YOU ESCAPED!" in out


def test_integrasi_back_riwayat_asli():
    main.puzzles = puzzles
    _, out = _jalankan(main.main, "back", "go main_studio", "go reception",
                       "back", "history", "quit")
    assert "Tidak ada ruangan sebelumnya" in out
    assert "1. Reception" in out and "2. Main Studio" in out
    assert "3. Reception" in out and "4. Main Studio" in out    # back tercatat di riwayat


if __name__ == "__main__":
    test_linked_list()
    test_stack()
    test_get_dan_can_attempt()
    test_check_answer()
    test_solve_puzzle()
    test_integrasi_alur_lengkap_asli()
    test_integrasi_back_riwayat_asli()
    print("Semua tes bagian Siti lulus.")
