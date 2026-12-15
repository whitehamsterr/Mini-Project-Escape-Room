"""Tes bagian Fitri (Queue, Graph/BFS, Game, alur main). Jalankan:  python test_fitri.py

Engine memakai Stack dan SinglyLinkedList punya Siti lewat Player. Kalau keduanya
belum berfungsi (masih kerangka), tes memakai pengganti sementara. Kalau sudah
berfungsi, tes memakai yang asli sehingga sekaligus menguji integrasi.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import game.player as player_module
from structures.linked_list import SinglyLinkedList
from structures.stack import Stack
from structures.queue import Queue
from structures.graph import Graph
from data.game_data import ROOMS, CONNECTIONS, HINTS
from game.engine import Game
import main
from test_agnia import _jalankan, _FakePuzzles   # helper input palsu dan puzzles palsu


class _FakeStack:
    def __init__(self): self._d = []
    def push(self, x): self._d.append(x)
    def pop(self): return self._d.pop() if self._d else None
    def peek(self): return self._d[-1] if self._d else None
    def is_empty(self): return not self._d
    def size(self): return len(self._d)


class _FakeList:
    def __init__(self): self._d = []
    def append_visit(self, room_id): self._d.append(room_id)
    def display_history(self, labels=None): return " -> ".join(self._d)
    def to_list(self): return list(self._d)
    def is_empty(self): return not self._d


if Stack().is_empty() is None:
    print("(Stack Siti belum berfungsi, memakai pengganti sementara)")
    player_module.Stack = _FakeStack
if SinglyLinkedList().is_empty() is None:
    print("(SinglyLinkedList Siti belum berfungsi, memakai pengganti sementara)")
    player_module.SinglyLinkedList = _FakeList


def _game_baru():
    g = Game()
    g.setup()
    return g


def test_queue():
    q = Queue()
    assert q.is_empty() and q.dequeue() is None and q.front() is None
    for x in "abc":
        q.enqueue(x)
    assert q.size() == 3 and q.front() == "a"
    assert [q.dequeue() for _ in range(4)] == ["a", "b", "c", None]


def test_graph():
    g = Graph()
    for a, b in CONNECTIONS:
        g.add_connection(a, b)
    g.add_connection("reception", "main_studio")          # ganda: tidak boleh dobel
    assert g.get_neighbors("reception").count("main_studio") == 1
    assert g.is_connected("main_studio", "reception")
    assert not g.is_connected("reception", "archive_room")
    assert g.get_neighbors("tidak_ada") == []
    assert g.bfs_path("reception", "transmission_room") == [
        "reception", "control_room", "managers_office", "transmission_room"]
    assert g.bfs_path("archive_room", "transmission_room") == [
        "archive_room", "control_room", "managers_office", "transmission_room"]
    assert g.bfs_path("reception", "reception") == ["reception"]
    assert g.bfs_path("reception", "tidak_ada") is None
    g.add_room("pulau")
    assert g.bfs_path("reception", "pulau") is None


def test_setup():
    g = _game_baru()
    assert g.player.current_room == "reception" and g.status == "playing"
    assert g.hint_queue.size() == len(HINTS)
    assert g.player.history.to_list() == ["reception"]
    assert len(g.graph.adjacency) == len(ROOMS)


def test_pindah_dan_akses():
    g = _game_baru()
    ok, pesan = g.move_to("archive_room")                  # tidak terhubung langsung
    assert not ok and "tidak ada jalan langsung" in pesan
    assert g.player.current_room == "reception"

    assert g.move_to("main_studio")[0]
    ok, pesan = g.move_to("archive_room")                  # terhubung tapi terkunci
    assert not ok and "Archive Key" in pesan

    assert g.go_back() == (True, "Kamu kembali ke Reception.")
    assert g.player.collect_item("archive_key", ROOMS)[0]
    assert g.move_to("main_studio")[0] and g.move_to("archive_room")[0]
    assert not g.move_to("archive_room")[0]                # sudah di sana
    assert not g.move_to("kamar_tidur")[0]                 # tidak ada
    assert g.move_to("control_room")[0]
    ok, pesan = g.move_to("managers_office")
    assert not ok and "Employee ID" in pesan


def test_back_dan_riwayat():
    g = _game_baru()
    ok, pesan = g.go_back()                                # stack kosong
    assert not ok and "Tidak ada ruangan sebelumnya" in pesan
    g.move_to("main_studio")
    g.move_to("reception")
    g.move_to("control_room")
    assert g.go_back()[0] and g.player.current_room == "reception"
    assert g.go_back()[0] and g.player.current_room == "main_studio"
    # riwayat mencatat semua perpindahan termasuk back; stack tidak
    assert g.player.history.to_list() == [
        "reception", "main_studio", "reception", "control_room",
        "reception", "main_studio"]


def test_use_item():
    g = _game_baru()
    assert g.use_item("") == (False, "Item '' tidak dikenal.")
    ok, pesan = g.use_item("old_cassette")                 # belum punya
    assert not ok and "tidak punya" in pesan

    g.player.inventory += ["old_cassette", "archive_key"]
    ok, pesan = g.use_item("old_cassette")                 # bukan di Control Room
    assert not ok and "tidak berguna" in pesan and g.active_puzzle is None
    ok, pesan = g.use_item("archive_key")
    assert not ok and "otomatis" in pesan

    g.player.current_room = "control_room"
    assert g.use_item("old_cassette") == (True, "Kamu memakai Old Cassette.")
    assert g.active_puzzle == "p1_frequency"

    g.player.puzzles_solved.append("p1_frequency")
    ok, pesan = g.use_item("old_cassette")
    assert not ok and "sudah selesai" in pesan and g.active_puzzle is None


def test_hint():
    g = _game_baru()
    ok, teks = g.get_hint()
    assert ok and HINTS[0] in teks
    assert ("Reception -> Control Room -> Manager's Office (butuh Employee ID) "
            "-> Transmission Room (butuh Master Key)") in teks

    g.player.inventory += ["employee_id", "master_key"]
    assert "(butuh" not in g.get_hint()[1].split("Jalur")[1]

    for _ in range(len(HINTS) - 2):
        assert g.get_hint()[0]
    ok, teks = g.get_hint()                                # antrean sudah kosong
    assert not ok and "Petunjuk sudah habis" in teks and "Jalur ke" in teks

    g.player.current_room = "transmission_room"
    assert "sudah berada di Transmission Room" in g.get_hint()[1]


def test_check_win():
    g = _game_baru()
    assert g.check_win() is False and g.status == "playing"
    g.player.puzzles_solved.append("p3_final")
    assert g.check_win() is True and g.status == "won"


def test_main_quit_dan_error():
    main.puzzles = _FakePuzzles()
    _, out = _jalankan(main.main, "", "dance", "go", "go kamar tidur", "quit")
    assert "Perintah kosong" in out and "tidak dikenal" in out
    assert "butuh ruangan tujuan" in out and "Ruangan 'kamar_tidur' tidak ada" in out
    assert "Terima kasih sudah bermain" in out


def test_main_alur_lengkap():
    """Dari Reception sampai ending lewat input pemain, sesuai urutan Tahap 1."""
    main.puzzles = _FakePuzzles()
    masukan = [
        "look", "take archive_key",
        "go Main Studio", "take old_cassette",
        "go archive_room", "take employee_id",
        "go control_room", "use old_cassette", "2",
        "go managers_office", "use employee_id", "1",
        "go transmission_room", "use frequency_note", "102.4", "001", "1",
    ]
    _, out = _jalankan(main.main, *masukan)
    assert "Archive Key" in out and "Frequency Note didapat" in out
    assert "dokumen rahasia" in out and "Master Key" in out
    assert "YOU ESCAPED!" in out and "MYSTERY SOLVED" in out


def _jalankan_putus(galat, *masukan):
    """Seperti _jalankan, tapi setelah masukan habis input() melempar galat (EOF / Ctrl+C)."""
    import builtins, contextlib, io
    antrean = iter(masukan)

    def palsu(prompt=""):
        try:
            return next(antrean)
        except StopIteration:
            raise galat

    asli = builtins.input
    builtins.input = palsu
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            main.main()
    finally:
        builtins.input = asli
    return buf.getvalue()


def test_main_putus_di_dalam_puzzle():
    """Ctrl+C / EOF saat puzzle tidak boleh membuat program crash."""
    main.puzzles = _FakePuzzles()
    jalur = ["take archive_key", "go main_studio", "take old_cassette",
             "go reception", "go control_room", "use old_cassette"]
    for galat in (EOFError, KeyboardInterrupt):
        for tambahan in ([], ["abc"], ["1"]):
            out = _jalankan_putus(galat, *jalur, *tambahan)
            assert "Terima kasih sudah bermain" in out


if __name__ == "__main__":
    test_queue()
    test_graph()
    test_setup()
    test_pindah_dan_akses()
    test_back_dan_riwayat()
    test_use_item()
    test_hint()
    test_check_win()
    test_main_quit_dan_error()
    test_main_alur_lengkap()
    test_main_putus_di_dalam_puzzle()
    print("Semua tes bagian Fitri lulus.")
