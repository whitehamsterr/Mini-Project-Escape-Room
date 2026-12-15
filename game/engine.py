"""Engine utama game: perpindahan ruangan, back, pemakaian item, hint BFS, dan kondisi menang."""

from data.game_data import CONNECTIONS, GOAL_ROOM, HINTS, ITEMS, PUZZLES, ROOMS, START_ROOM
from game.player import Player
from structures.graph import Graph
from structures.queue import Queue


class Game:
    """Mengelola state permainan, graf ruangan, antrean petunjuk, dan aksi pemain."""

    def __init__(self):
        self.player = Player(START_ROOM)
        self.graph = Graph()
        self.hint_queue = Queue()
        self.status = "playing"
        self.active_puzzle = None

    def setup(self):
        """Inisialisasi ulang seluruh state permainan."""
        self.player = Player(START_ROOM)
        self.graph = Graph()
        for room_id in ROOMS:
            self.graph.add_room(room_id)
        for room_a, room_b in CONNECTIONS:
            self.graph.add_connection(room_a, room_b)

        self.hint_queue = Queue()
        for hint in HINTS:
            self.hint_queue.enqueue(hint)

        self.player.history.append_visit(START_ROOM)
        self.status = "playing"
        self.active_puzzle = None

    def can_enter(self, room_id):
        """Periksa apakah pemain memiliki item syarat untuk memasuki room_id."""
        room = ROOMS.get(room_id)
        if not room:
            return (False, f"Ruangan '{room_id}' tidak ada.")
        req = room.get("requires")
        if req and not self.player.has_item(req):
            return (False, f"{room['name']} terkunci. Kamu butuh {ITEMS[req]['name']}.")
        return (True, "")

    def move_to(self, target_room):
        """Pindah ke ruangan terhubung jika akses terpenuhi."""
        if target_room not in ROOMS:
            return (False, f"Ruangan '{target_room}' tidak ada.")

        if target_room == self.player.current_room:
            return (False, f"Kamu sudah berada di {ROOMS[target_room]['name']}.")

        if not self.graph.is_connected(self.player.current_room, target_room):
            cur_name = ROOMS[self.player.current_room]["name"]
            dst_name = ROOMS[target_room]["name"]
            return (False, f"Dari {cur_name} tidak ada jalan langsung ke {dst_name}.")

        ok, msg = self.can_enter(target_room)
        if not ok:
            return (False, msg)

        self.player.back_stack.push(self.player.current_room)
        self.player.current_room = target_room
        self.player.history.append_visit(target_room)
        self.active_puzzle = None
        return (True, f"Kamu pindah ke {ROOMS[target_room]['name']}.")

    def go_back(self):
        """Kembali ke ruangan sebelumnya menggunakan Stack."""
        if self.player.back_stack.is_empty():
            return (False, "Tidak ada ruangan sebelumnya.")

        prev_room = self.player.back_stack.pop()
        self.player.current_room = prev_room
        self.player.history.append_visit(prev_room)
        self.active_puzzle = None
        return (True, f"Kamu kembali ke {ROOMS[prev_room]['name']}.")

    def use_item(self, item_id):
        """Gunakan item di ruangan saat ini. Mengaktifkan puzzle jika cocok."""
        self.active_puzzle = None

        if item_id not in ITEMS:
            return (False, f"Item '{item_id}' tidak dikenal.")

        if not self.player.has_item(item_id):
            return (False, f"Kamu tidak punya {ITEMS[item_id]['name']}.")

        puzzle_items = {p["needs_item"] for p in PUZZLES.values()}
        if item_id not in puzzle_items:
            return (
                False,
                f"{ITEMS[item_id]['name']} dipakai otomatis saat masuk ke ruangan yang terkunci.",
            )

        room = ROOMS[self.player.current_room]
        puzzle_id = room.get("puzzle")
        if puzzle_id is None or PUZZLES[puzzle_id]["needs_item"] != item_id:
            return (False, f"{ITEMS[item_id]['name']} tidak berguna di ruangan ini.")

        if puzzle_id in self.player.puzzles_solved:
            return (False, "Puzzle di ruangan ini sudah selesai.")

        self.active_puzzle = puzzle_id
        return (True, f"Kamu memakai {ITEMS[item_id]['name']}.")

    def get_hint(self):
        """Ambil petunjuk berikutnya dari Queue dan tampilkan jalur BFS ke Transmission Room."""
        if not self.hint_queue.is_empty():
            hint_text = self.hint_queue.dequeue()
            ok = True
            header = f"Petunjuk: {hint_text}"
        else:
            ok = False
            header = "Petunjuk sudah habis."

        goal_name = ROOMS[GOAL_ROOM]["name"]
        if self.player.current_room == GOAL_ROOM:
            path_line = f"Kamu sudah berada di {goal_name}."
        else:
            path = self.graph.bfs_path(self.player.current_room, GOAL_ROOM)
            if path:
                labels = []
                for rid in path:
                    name = ROOMS[rid]["name"]
                    req = ROOMS[rid].get("requires")
                    if rid != self.player.current_room and req and not self.player.has_item(req):
                        name = f"{name} (butuh {ITEMS[req]['name']})"
                    labels.append(name)
                path_line = f"Jalur ke {goal_name}: " + " -> ".join(labels)
            else:
                path_line = f"Tidak ada jalur ke {goal_name}."

        return (ok, f"{header}\n{path_line}")

    def check_win(self):
        """Periksa apakah puzzle terakhir sudah diselesaikan."""
        if "p3_final" in self.player.puzzles_solved:
            self.status = "won"
            return True
        return False
