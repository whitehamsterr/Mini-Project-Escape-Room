"""Titik masuk CLI untuk game The Last Broadcast."""

from data.game_data import ENDING_TEXT, ITEMS, PUZZLES, ROOMS
from game import puzzles
from game.engine import Game

COMMANDS_NO_ARG = {"look", "back", "inventory", "history", "map", "hint", "help", "quit"}
COMMANDS_WITH_ARG = {"go", "take", "use"}


def _normalize_id(text):
    cleaned = text.strip().lower().replace("'", "").replace("\u2019", "")
    parts = cleaned.replace("-", " ").split()
    return "_".join(parts)


def parse_command(raw_input):
    """Parse input mentah pemain menjadi (valid, perintah, argumen_atau_pesan_error)."""
    stripped = raw_input.strip()
    if not stripped:
        return (False, "", "Perintah kosong. Ketik 'help' untuk melihat daftar perintah.")

    parts = stripped.split()
    cmd = parts[0].lower()
    arg_raw = " ".join(parts[1:])

    if cmd not in COMMANDS_NO_ARG and cmd not in COMMANDS_WITH_ARG:
        return (False, "", f"Perintah '{cmd}' tidak dikenal. Ketik 'help' untuk bantuan.")

    if cmd in COMMANDS_WITH_ARG:
        if not arg_raw:
            if cmd == "go":
                return (False, "", "Perintah 'go' butuh ruangan tujuan. Contoh: go main_studio")
            if cmd == "take":
                return (False, "", "Perintah 'take' butuh nama item. Contoh: take archive_key")
            return (False, "", "Perintah 'use' butuh nama item. Contoh: use old_cassette")
        return (True, cmd, _normalize_id(arg_raw))

    return (True, cmd, "")


def validate_room_id(room_id, rooms=ROOMS):
    """Validasi apakah room_id terdaftar di ROOMS."""
    if room_id in rooms:
        return (True, "")
    return (False, f"Ruangan '{room_id}' tidak ada.")


def ask_choice(options, allow_cancel=False):
    """Tampilkan daftar pilihan bernomor dan baca input angka yang valid dari pemain."""
    for idx, opt in enumerate(options, start=1):
        print(f"  {idx}. {opt}")
    if allow_cancel:
        print("  0. Batal")

    while True:
        raw = input("Pilih nomor: ").strip()
        if not raw:
            print("Input kosong. Silakan masukkan pilihan.")
            continue
        if not (raw.isascii() and raw.isdigit()):
            print("Masukkan angka saja.")
            continue

        num = int(raw)
        if allow_cancel and num == 0:
            return 0
        if 1 <= num <= len(options):
            return num
        print(f"Pilihan harus antara 1 dan {len(options)}.")


def ask_puzzle_answer(puzzle_id, puzzle_data):
    """Minta jawaban puzzle dari pemain. Kembalikan None jika pemain memilih batal."""
    text_prompts = puzzle_data.get("text_prompts")
    if text_prompts:
        texts = []
        for prompt in text_prompts:
            while True:
                raw = input(prompt).strip()
                if not raw:
                    print("Input kosong. Ketik jawaban atau 'batal' untuk keluar.")
                    continue
                if raw.lower() in ("batal", "0"):
                    return None
                texts.append(raw)
                break
        print("Konfirmasi aktivasi siaran:")
        confirm = ask_choice(puzzle_data["options"], allow_cancel=True)
        if confirm == 0:
            return None
        return (texts, confirm)

    choice = ask_choice(puzzle_data["options"], allow_cancel=True)
    if choice == 0:
        return None
    return choice


def run_puzzle(puzzle_id, player, puzzle_mod=None, puzzles_data=PUZZLES):
    """Jalankan alur interaktif satu puzzle sampai selesai atau dibatalkan."""
    if puzzle_mod is None:
        puzzle_mod = puzzles

    ok, msg = puzzle_mod.can_attempt(puzzle_id, player)
    if not ok:
        print(msg)
        return False

    pdata = puzzles_data[puzzle_id]
    print(f"\n--- {pdata['title']} ---")
    print(pdata["prompt"])

    while True:
        answer = ask_puzzle_answer(puzzle_id, pdata)
        if answer is None:
            print("Kamu menutup puzzle.")
            return False

        if puzzle_mod.check_answer(puzzle_id, answer):
            puzzle_mod.solve_puzzle(puzzle_id, player)
            print(pdata["success_text"])
            reward = pdata.get("reward")
            if reward and reward in ITEMS:
                print(f"{ITEMS[reward]['name']} didapat!")
            return True

        print("Jawaban salah. Coba lagi (atau ketik 0 / batal untuk keluar).")


def format_map(graph, rooms, current_room, inventory):
    """Format peta koneksi ruangan dengan penanda posisi pemain dan ruangan terkunci."""
    lines = [f"Kamu di: {rooms[current_room]['name']}"]
    for rid, room in rooms.items():
        prefix = "* " if rid == current_room else "  "
        neighbors = graph.get_neighbors(rid)
        formatted_neighbors = []
        for nid in neighbors:
            n_label = rooms[nid]["name"]
            req = rooms[nid].get("requires")
            if req and req not in inventory:
                n_label = f"{n_label} [terkunci]"
            formatted_neighbors.append(n_label)
        lines.append(f"{prefix}{room['name']} -> {', '.join(formatted_neighbors)}")
    return (True, "\n".join(lines))


def print_ending():
    """Cetak teks ending ketika pemain berhasil menyelesaikan permainan."""
    print(ENDING_TEXT)


def print_help():
    """Cetak daftar perintah yang tersedia."""
    print(
        "Daftar perintah:\n"
        "  look          - Lihat ruangan dan barang yang tersedia\n"
        "  go <ruangan>  - Pindah ke ruangan terhubung (contoh: go main_studio)\n"
        "  back          - Kembali ke ruangan sebelumnya\n"
        "  take <item>   - Ambil item (contoh: take archive_key)\n"
        "  use <item>    - Pakai item (contoh: use old_cassette)\n"
        "  inventory     - Lihat barang yang dibawa\n"
        "  history       - Lihat riwayat kunjungan ruangan\n"
        "  map           - Lihat peta ruangan dan koneksinya\n"
        "  hint          - Petunjuk berikutnya dan jalur terpendek\n"
        "  help          - Tampilkan bantuan ini\n"
        "  quit          - Keluar dari game"
    )


def main():
    """Loop utama permainan The Last Broadcast."""
    game = Game()
    game.setup()

    print("============================================================")
    print("                    THE LAST BROADCAST")
    print("============================================================")
    print(
        "Kamu menerima pesan tanpa nama: 'Datanglah ke gedung Radio Arunika.\n"
        "Selesaikan siaran yang terhenti.' Begitu masuk, pintu depan terkunci.\n"
        "Ketik 'help' untuk melihat daftar perintah.\n"
    )
    _, intro_room = game.player.inspect_room(ROOMS, ITEMS)
    print(intro_room)

    room_labels = {rid: r["name"] for rid, r in ROOMS.items()}

    try:
        while game.status == "playing":
            raw = input("\n> ")
            ok, cmd, arg = parse_command(raw)
            if not ok:
                print(arg)
                continue

            if cmd == "quit":
                print("Terima kasih sudah bermain.")
                break
            if cmd == "help":
                print_help()
            elif cmd == "look":
                _, msg = game.player.inspect_room(ROOMS, ITEMS)
                print(msg)
            elif cmd == "go":
                ok_room, err_room = validate_room_id(arg, ROOMS)
                if not ok_room:
                    print(err_room)
                    continue
                ok_move, msg = game.move_to(arg)
                print(msg)
                if ok_move:
                    _, desc = game.player.inspect_room(ROOMS, ITEMS)
                    print(desc)
            elif cmd == "back":
                _, msg = game.go_back()
                print(msg)
            elif cmd == "take":
                _, msg = game.player.collect_item(arg, ROOMS, ITEMS)
                print(msg)
            elif cmd == "use":
                ok_use, msg = game.use_item(arg)
                print(msg)
                if ok_use and game.active_puzzle:
                    solved = run_puzzle(game.active_puzzle, game.player, puzzles, PUZZLES)
                    game.active_puzzle = None
                    if solved and game.check_win():
                        print_ending()
                        break
            elif cmd == "inventory":
                _, msg = game.player.show_inventory(ITEMS)
                print(msg)
            elif cmd == "history":
                print(game.player.history.display_history(room_labels))
            elif cmd == "map":
                _, msg = format_map(game.graph, ROOMS, game.player.current_room, game.player.inventory)
                print(msg)
            elif cmd == "hint":
                _, msg = game.get_hint()
                print(msg)
    except (EOFError, KeyboardInterrupt):
        print("\nTerima kasih sudah bermain.")


if __name__ == "__main__":
    main()
