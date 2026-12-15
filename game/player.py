"""Model Player: posisi ruangan, inventaris, item terambil, puzzle selesai, riwayat, dan stack."""

from data.game_data import ITEMS, PUZZLES, ROOMS, START_ROOM
from structures.linked_list import SinglyLinkedList
from structures.stack import Stack


class Player:
    """Representasi status pemain selama permainan berlangsung."""

    def __init__(self, start_room=START_ROOM):
        self.current_room = start_room
        self.inventory = []
        self.taken_items = set()
        self.puzzles_solved = []
        self.history = SinglyLinkedList()
        self.back_stack = Stack()

    def has_item(self, item_id):
        """Periksa apakah item_id ada di inventaris pemain."""
        return item_id in self.inventory

    def collect_item(self, item_id, rooms=ROOMS, items=ITEMS):
        """Ambil item dari ruangan saat ini. Kembalikan (berhasil, pesan)."""
        if not item_id:
            return (False, "Sebutkan nama item yang ingin diambil.")

        if item_id in self.taken_items:
            return (False, "Item sudah diambil.")

        room = rooms.get(self.current_room)
        if not room or item_id not in room["items"]:
            return (False, f"Item '{item_id}' tidak ada di ruangan ini.")

        self.inventory.append(item_id)
        self.taken_items.add(item_id)
        item_name = items[item_id]["name"] if item_id in items else item_id
        return (True, f"Kamu mengambil {item_name}.")

    def inspect_room(self, rooms=ROOMS, items=ITEMS, puzzles=PUZZLES):
        """Tampilkan deskripsi ruangan saat ini, barang tersedia, dan petunjuk puzzle."""
        room = rooms.get(self.current_room)
        if not room:
            return (False, "Ruangan tidak dikenal.")

        available_items = [
            items[item_id]["name"] if item_id in items else item_id
            for item_id in room["items"]
            if item_id not in self.taken_items
        ]
        barang_str = ", ".join(available_items) if available_items else "Tidak ada."

        lines = [
            f"=== {room['name']} ===",
            room["description"],
            f"Barang di ruangan: {barang_str}",
        ]

        puzzle_id = room.get("puzzle")
        if puzzle_id and puzzle_id not in self.puzzles_solved:
            puzzle = puzzles.get(puzzle_id)
            if puzzle:
                req_item = puzzle["needs_item"]
                req_name = items[req_item]["name"] if req_item in items else req_item
                lines.append(
                    f"Ada perangkat yang bisa dipakai di sini (coba gunakan {req_name})."
                )

        return (True, "\n".join(lines))

    def show_inventory(self, items=ITEMS):
        """Tampilkan daftar item yang sedang dibawa pemain."""
        if not self.inventory:
            return (True, "Inventaris kosong.")

        lines = ["Inventaris:"]
        for item_id in self.inventory:
            if item_id in items:
                lines.append(f"- {items[item_id]['name']}: {items[item_id]['description']}")
            else:
                lines.append(f"- {item_id}")
        return (True, "\n".join(lines))
