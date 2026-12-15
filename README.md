# The Last Broadcast

Escape room puzzle simulator berbasis teks (Python CLI / terminal).
Proyek Praktikum Struktur Data, Kelompok 1.

Kamu menerima pesan tanpa nama: *"Datanglah ke gedung Radio Arunika. Selesaikan siaran yang terhenti."*
Begitu masuk, pintu depan terkunci. Pintu hanya terbuka kalau pemancar di Transmission Room berhasil
dinyalakan. Kumpulkan item, pecahkan 3 puzzle, dan ungkap apa yang sebenarnya terjadi pada siaran terakhir
Radio Arunika.

| Komponen | Isi |
| --- | --- |
| Genre | Mystery, Suspense, Investigation |
| Ruangan | 6 (mulai di Reception, berakhir di Transmission Room) |
| Item | 5 |
| Puzzle | 3 (bisa dicoba ulang tanpa batas) |
| Kesulitan | Easy: tidak ada nyawa dan tidak ada game over |
| Ending | Plot twist |

## Cara menjalankan

Butuh Python 3 (dikembangkan dan diuji di Python 3.12; kode hanya memakai fitur standar, tanpa library
tambahan).

```
cd the_last_broadcast
python main.py
```

Jalankan dari folder `the_last_broadcast`. Jangan jalankan file di dalam `structures/` secara langsung
(lihat bagian Pengujian).

## Perintah pemain

| Perintah | Fungsi |
| --- | --- |
| `look` | Lihat ruangan dan barang yang bisa diambil |
| `go <ruangan>` | Pindah ke ruangan terhubung, contoh: `go main_studio` |
| `back` | Kembali ke ruangan sebelumnya |
| `take <item>` | Ambil item, contoh: `take archive_key` |
| `use <item>` | Pakai item, contoh: `use old_cassette` (memulai puzzle kalau cocok) |
| `inventory` | Lihat barang yang dibawa |
| `history` | Lihat riwayat ruangan yang dikunjungi |
| `map` | Lihat ruangan dan koneksinya (`[terkunci]` kalau belum punya syarat aksesnya) |
| `hint` | Petunjuk berikutnya dan jalur terpendek ke Transmission Room |
| `help` | Tampilkan daftar perintah |
| `quit` | Keluar dari game |

Nama ruangan dan item boleh diketik bebas: `go Main Studio`, `go main_studio`, `take Archive Key`, dan
`go Manager's Office` semuanya diterima. Di menu puzzle, ketik `0` (atau `batal` untuk isian teks) untuk
menutup puzzle.

## Struktur folder

```
the_last_broadcast/
├── main.py                  menu, parsing input, dan loop permainan
├── data/
│   └── game_data.py         ROOMS, ITEMS, PUZZLES, CONNECTIONS, HINTS, ENDING_TEXT
├── models/
│   └── node.py              Node untuk linked list
├── structures/
│   ├── linked_list.py       SinglyLinkedList (riwayat kunjungan)
│   ├── stack.py             Stack (perintah back)
│   ├── queue.py             Queue (antrean petunjuk)
│   └── graph.py             Graph (adjacency list) dan BFS
├── game/
│   ├── player.py            Player: inventaris, ambil item, tampilan ruangan
│   ├── puzzles.py           logika puzzle 1-3
│   └── engine.py            Game: pindah ruangan, pakai item, hint, kondisi menang
├── test_agnia.py            tes data, Player, dan menu
├── test_fitri.py            tes Queue, Graph/BFS, Game, dan alur main
├── test_siti.py             tes linked list, stack, puzzles, dan integrasi penuh
└── README.md
```

## Struktur data yang dipakai

| Kebutuhan | Struktur data | Lokasi |
| --- | --- | --- |
| Data ruangan, item, puzzle | Dictionary | `data/game_data.py` |
| Inventaris pemain | Array List (`list`) | `Player.inventory` |
| Cegah ambil item dua kali | `set` | `Player.taken_items` |
| Riwayat kunjungan | Single Linked List | `Player.history` |
| Perintah `back` | Stack | `Player.back_stack` |
| Antrean petunjuk | Queue | `Game.hint_queue` |
| Hubungan antar ruangan | Graph (adjacency list) | `Game.graph` |
| Jalur terpendek di `hint` | BFS (memakai Queue buatan sendiri) | `Graph.bfs_path` |

BFS hanya melihat koneksi graph, tidak melihat kunci. Syarat akses ruangan dicek terpisah di
`Game.can_enter`, lalu `hint` menambahkan keterangan seperti `Manager's Office (butuh Employee ID)` untuk
ruangan di jalur yang masih terkunci.

### Batasan perintah `back`

- `back_stack` hanya menyimpan jalur yang benar-benar dilalui pemain, bukan semua ruangan yang terhubung.
- Ruangan yang sudah di-pop tidak bisa di-redo (tidak ada fitur maju).
- `back` tidak mengecek ulang syarat akses, karena pemain pasti pernah masuk ke ruangan itu.
- Riwayat (Linked List) mencatat semua perpindahan termasuk `back`, jadi isi Stack dan Linked List
  memang berbeda.

## Konvensi kode

- Fungsi aksi pemain (pindah, ambil, pakai, jawab) mengembalikan tuple `(berhasil, pesan)` dan tidak
  mencetak sendiri. Pencetakan dan input hanya di `main.py`.
- File di `structures/` dan `models/` tidak boleh mengimpor dari `game/` atau `data/`, supaya struktur data
  bisa diuji tanpa game.
- ID memakai huruf kecil dan underscore: ruangan (`main_studio`), item (`old_cassette`), puzzle
  (`p1_frequency`, `p2_employee`, `p3_final`).
- Jawaban puzzle: `p1` dan `p2` berupa nomor pilihan (mulai dari 1). `p3` berupa tuple
  `(["102.4", "001"], 1)`: dua isian teks lalu nomor konfirmasi (1 = YES).

## Pengujian

Jalankan dari folder `the_last_broadcast`:

```
python test_agnia.py
python test_fitri.py
python test_siti.py
```

Tes mandiri tiap struktur data (jalankan sebagai modul, bukan sebagai file):

```
python -m structures.linked_list
python -m structures.stack
python -m structures.queue
python -m structures.graph
```

Kalau memakai `pytest`, cukup `python -m pytest` dari folder yang sama.

`test_siti.py` juga memainkan seluruh game dari Reception sampai ending lewat input terskrip, memakai file
asli semua anggota.

## Pembagian tugas

| Anggota | File |
| --- | --- |
| Agnia | `data/game_data.py`, `game/player.py`, bagian menu di `main.py` |
| Siti | `models/node.py`, `structures/linked_list.py`, `structures/stack.py`, `game/puzzles.py` |
| Fitri | `structures/queue.py`, `structures/graph.py`, `game/engine.py`, alur `main()` di `main.py` |
| Yasameen (anggota tidak tetap) | Pengujian, README, dokumen rancangan |

## Catatan dan batasan

- `hint` mengeluarkan petunjuk secara berurutan dari antrean, bukan menyesuaikan progres pemain. Jalur
  BFS yang ditampilkan di bawahnya selalu mengikuti posisi pemain saat itu.
- Bentuk `p3_final` (dua isian teks, lalu konfirmasi YES/NO) adalah usulan dan perlu disepakati bersama
  kalau mau diubah. Perubahan ada di `ask_puzzle_answer` (`main.py`) dan `check_answer` (`game/puzzles.py`).
- Tidak ada fitur simpan game.

## Kunci permainan (SPOILER, untuk tim dan demo)

<details>
<summary>Buka kalau perlu</summary>

Urutan yang disarankan:

1. Reception: `take archive_key`
2. Main Studio: `take old_cassette`, baca jadwal siaran
3. Archive Room (butuh Archive Key): `take employee_id`, baca daftar pegawai dan laporan 1998
4. Control Room: `use old_cassette`, jawab **102.4 MHz** (pilihan 2), dapat Frequency Note
5. Manager's Office (butuh Employee ID): `use employee_id`, jawab **001** (pilihan 1), dapat Master Key
6. Transmission Room (butuh Master Key): `use frequency_note`, isi frekuensi **102.4**, ID operator
   **001**, lalu pilih **YES** (pilihan 1)

</details>
