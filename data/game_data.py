"""Data statis untuk game The Last Broadcast (ruangan, item, puzzle, graf, petunjuk, ending)."""

START_ROOM = "reception"
GOAL_ROOM = "transmission_room"

ROOMS = {
    "reception": {
        "name": "Reception",
        "description": (
            "Lobi gedung Radio Arunika yang redup dan berdebu. Pintu masuk utama terkunci rapat "
            "dari sistem pemancar. Di meja resepsionis terdapat papan nama tua dan sebuah kunci."
        ),
        "items": ["archive_key"],
        "requires": None,
        "puzzle": None,
    },
    "main_studio": {
        "name": "Main Studio",
        "description": (
            "Studio siaran utama dengan mikrofon gantung dan kaca kedap suara. Di papan jadwal siaran "
            "tertulis: 'Siaran Khusus 17 Agustus 1998 — Frekuensi Utama 102.4 MHz — TERHENTI'."
        ),
        "items": ["old_cassette"],
        "requires": None,
        "puzzle": None,
    },
    "archive_room": {
        "name": "Archive Room",
        "description": (
            "Ruang arsip penuh rak kaset dan map tua. Laporan insiden 1998 dan daftar pegawai "
            "tergeletak di meja: Operator #001 (Adrian) tercatat sebagai penyiar terakhir malam itu."
        ),
        "items": ["employee_id"],
        "requires": "archive_key",
        "puzzle": None,
    },
    "control_room": {
        "name": "Control Room",
        "description": (
            "Ruang kontrol audio dengan deretan mixer dan pemutar kaset analog yang masih menyala. "
            "Sepertinya rekaman kaset lama bisa diputar di konsol ini untuk mencari frekuensi siaran."
        ),
        "items": [],
        "requires": None,
        "puzzle": "p1_frequency",
    },
    "managers_office": {
        "name": "Manager's Office",
        "description": (
            "Kantor manajer stasiun yang sunyi. Di atas meja terdapat terminal komputer keamanan "
            "yang meminta verifikasi nomor identitas pegawai untuk membuka brankas dokumen rahasia."
        ),
        "items": [],
        "requires": "employee_id",
        "puzzle": "p2_employee",
    },
    "transmission_room": {
        "name": "Transmission Room",
        "description": (
            "Ruang pemancar utama Radio Arunika. Panel transmisi besar berkedip merah menunggu "
            "frekuensi siaran dan ID operator dimasukkan agar siaran terakhir dapat diselesaikan."
        ),
        "items": [],
        "requires": "master_key",
        "puzzle": "p3_final",
    },
}

ITEMS = {
    "archive_key": {
        "name": "Archive Key",
        "description": "Kunci logam berlabel 'Archive Room'.",
    },
    "old_cassette": {
        "name": "Old Cassette",
        "description": "Kaset rekaman tua bertuliskan 'Siaran Terakhir - 1998'.",
    },
    "employee_id": {
        "name": "Employee ID",
        "description": "Kartu identitas pegawai Radio Arunika milik Adrian (ID: 001).",
    },
    "frequency_note": {
        "name": "Frequency Note",
        "description": "Catatan frekuensi darurat Radio Arunika: 102.4 MHz.",
    },
    "master_key": {
        "name": "Master Key",
        "description": "Kunci utama untuk membuka Transmission Room.",
    },
}

PUZZLES = {
    "p1_frequency": {
        "room": "control_room",
        "needs_item": "old_cassette",
        "reward": "frequency_note",
        "title": "Kalibrasi Frekuensi Rekaman",
        "prompt": (
            "Kaset lama berputar dengan suara statis. Pilih frekuensi yang sesuai dengan jadwal "
            "siaran terakhir Radio Arunika agar rekaman terdengar jelas:"
        ),
        "options": ["98.5 MHz", "102.4 MHz", "105.6 MHz"],
        "answer": 2,
        "success_text": (
            "Suara statis menghilang! Rekaman 17 Agustus 1998 terdengar jelas: "
            "'Ini Adrian, operator 001. Siaran ini diputus paksa... lanjutkan di 102.4 MHz!'"
        ),
    },
    "p2_employee": {
        "room": "managers_office",
        "needs_item": "employee_id",
        "reward": "master_key",
        "title": "Verifikasi Terminal Manajer",
        "prompt": (
            "Terminal keamanan meminta ID operator yang bertanggung jawab atas siaran terakhir "
            "Radio Arunika tahun 1998:"
        ),
        "options": ["001", "002", "007"],
        "answer": 1,
        "success_text": (
            "Akses diterima! Laci terbuka memperlihatkan dokumen rahasia tentang penutupan paksa "
            "Radio Arunika dan sebuah kunci utama."
        ),
    },
    "p3_final": {
        "room": "transmission_room",
        "needs_item": "frequency_note",
        "reward": None,
        "title": "Aktivasi Pemancar Siaran Terakhir",
        "prompt": (
            "Panel pemancar siap diaktifkan. Masukkan frekuensi siaran dan ID operator, "
            "lalu konfirmasi untuk memancarkan siaran terakhir:"
        ),
        "text_prompts": [
            "Frekuensi siaran (MHz): ",
            "ID operator: ",
        ],
        "options": ["YES", "NO"],
        "answer": 1,
        "success_text": (
            "Pemancar menyala penuh! Gelombang 102.4 MHz kembali mengudara dan kunci pintu utama "
            "terbuka secara otomatis."
        ),
    },
}

CONNECTIONS = [
    ("reception", "main_studio"),
    ("reception", "control_room"),
    ("main_studio", "archive_room"),
    ("archive_room", "control_room"),
    ("control_room", "managers_office"),
    ("managers_office", "transmission_room"),
]

HINTS = [
    "Periksa Reception dan ambil Archive Key sebelum menjelajah lebih jauh.",
    "Kunjungi Main Studio untuk mengambil Old Cassette dan baca papan jadwal siaran.",
    "Gunakan Archive Key untuk masuk ke Archive Room dan ambil Employee ID.",
    "Putar Old Cassette di Control Room pada frekuensi 102.4 MHz untuk mendapat Frequency Note.",
    "Masuk ke Manager's Office dengan Employee ID dan verifikasi ID 001 untuk mendapat Master Key.",
    "Masuk ke Transmission Room, pakai Frequency Note, masukkan 102.4 dan 001, lalu pilih YES.",
]

ENDING_TEXT = """============================================================
                    THE LAST BROADCAST
                      MYSTERY SOLVED!
============================================================

Begitu pemancar aktif di frekuensi 102.4 MHz, rekaman lengkap
siaran terakhir Radio Arunika akhirnya mengudara ke seluruh kota.

Layar monitor berkedip dan menampilkan pesan terakhir:
"Terima kasih telah menyelesaikan siaranku. Namaku ADRIAN —
dan pesan tanpa nama yang membawamu ke sini adalah siaran
terjadwalku sejak 17 Agustus 1998."

Suara kunci elektronik berbunyi dari arah lobi. Pintu utama
terbuka lebar menyambut cahaya pagi.

                       YOU ESCAPED!
============================================================"""
