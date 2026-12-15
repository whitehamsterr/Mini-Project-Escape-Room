"""Logika puzzle 1 sampai 3 untuk game The Last Broadcast."""

from data.game_data import ITEMS, PUZZLES, ROOMS


def get_puzzle(puzzle_id):
    """Ambil data puzzle berdasarkan ID, atau None jika tidak ditemukan."""
    return PUZZLES.get(puzzle_id)


def can_attempt(puzzle_id, player):
    """Periksa apakah pemain memenuhi syarat untuk mencoba puzzle_id."""
    puzzle = get_puzzle(puzzle_id)
    if puzzle is None:
        return (False, "Puzzle tidak dikenal.")

    if puzzle_id in player.puzzles_solved:
        return (False, "Puzzle ini sudah selesai.")

    if player.current_room != puzzle["room"]:
        room_name = ROOMS[puzzle["room"]]["name"]
        return (False, f"Puzzle ini hanya bisa dikerjakan di {room_name}.")

    needs_item = puzzle["needs_item"]
    if not player.has_item(needs_item):
        item_name = ITEMS[needs_item]["name"]
        return (False, f"Kamu belum punya item yang dibutuhkan: {item_name}.")

    return (True, "")


def _normalize_frequency(text):
    cleaned = text.strip().lower().replace(",", ".")
    if cleaned.endswith("mhz"):
        cleaned = cleaned[:-3].strip()
    return cleaned


def check_answer(puzzle_id, answer):
    """Validasi jawaban pemain untuk puzzle_id."""
    puzzle = get_puzzle(puzzle_id)
    if puzzle is None:
        return False

    if puzzle_id == "p3_final":
        if not isinstance(answer, (tuple, list)) or len(answer) != 2:
            return False
        texts, confirm = answer
        if not isinstance(texts, (tuple, list)) or len(texts) != 2:
            return False
        if not all(isinstance(t, str) for t in texts):
            return False
        if isinstance(confirm, bool) or not isinstance(confirm, int):
            return False
        freq = _normalize_frequency(texts[0])
        operator_id = texts[1].strip()
        return freq == "102.4" and operator_id == "001" and confirm == puzzle["answer"]

    if isinstance(answer, bool) or not isinstance(answer, int):
        return False
    return answer == puzzle["answer"]


def solve_puzzle(puzzle_id, player):
    """Tandai puzzle sebagai selesai dan berikan item hadiah jika ada."""
    puzzle = get_puzzle(puzzle_id)
    if puzzle is None:
        return (False, "Puzzle tidak dikenal.")

    if puzzle_id in player.puzzles_solved:
        return (False, "Puzzle ini sudah selesai.")

    player.puzzles_solved.append(puzzle_id)
    reward = puzzle.get("reward")
    if reward:
        if reward not in player.inventory:
            player.inventory.append(reward)
        reward_name = ITEMS[reward]["name"]
        return (True, f"Puzzle selesai! {reward_name} didapat.")

    return (True, "Puzzle selesai!")
