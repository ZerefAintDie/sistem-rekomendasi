"""Fictional display names for track and user IDs (presentation only).

The Deezer data has IDs only. For a presentation, each ID gets a made-up Indonesian
title (tracks) or person name (users). Names are:
- fictional: generated from word lists, never a real song or a real listener;
- deterministic: same ID set + seed -> same names on every run;
- unique within the catalog / user list (open addressing over the name space).

Only the web UI uses them. Traces, JSON downloads, metrics and the model keep raw IDs.
"""
import hashlib
from dataclasses import dataclass, field

# Track title parts: "<noun> <adjective>", "<noun> <phrase>", "<noun> <adjective> <phrase>".
NOUNS = [
    "Senja", "Hujan", "Langit", "Rindu", "Bulan", "Pagi", "Malam", "Laut", "Angin", "Kopi",
    "Jalan", "Kota", "Bintang", "Pelangi", "Ombak", "Daun", "Embun", "Cahaya", "Kabut", "Pelabuhan",
    "Stasiun", "Jendela", "Taman", "Sungai", "Gunung", "Lampu", "Surat", "Kereta", "Payung", "Mimpi",
    "Fajar", "Gerimis", "Pantai", "Atap", "Halte", "Musim", "Ruang", "Pesan", "Bayang", "Detik",
    "Peron", "Dermaga", "Kemarau", "Badai", "Matahari", "Pasir", "Karang", "Lentera", "Sore", "Dini Hari",
    "Akhir Pekan", "Tikungan", "Jembatan", "Rumah", "Kamar", "Balkon", "Gang", "Pasar", "Layang-layang", "Sepeda",
    "Radio", "Kaset", "Halaman", "Teras",
]
ADJECTIVES = [
    "Biru", "Sunyi", "Lama", "Pertama", "Terakhir", "Jingga", "Hangat", "Dingin", "Pelan", "Jauh",
    "Basah", "Kecil", "Panjang", "Kelabu", "Diam", "Baru", "Kosong", "Ramai", "Tenang", "Redup",
    "Terang", "Asing", "Hilang", "Rahasia", "Sederhana", "Manis", "Pahit", "Lembut", "Liar", "Ungu",
    "Hijau", "Merah", "Putih", "Teduh", "Sepi", "Riang", "Sendu", "Lugu", "Patah", "Utuh",
    "Bisu", "Lelah", "Ringan", "Berat", "Sejuk", "Terik", "Samar", "Abadi",
]
PHRASES = [
    "di Kota Lama", "di Ujung Jalan", "dari Seberang", "di Balik Jendela", "untuk Kamu", "Sebelum Tidur",
    "Setelah Hujan", "di Bulan Juni", "di Bulan Desember", "Tanpa Nama", "di Tepi Laut", "Menuju Pulang",
    "di Atas Atap", "di Persimpangan", "dari Utara", "dari Selatan", "di Kereta Terakhir", "Jam Tiga Pagi",
    "di Akhir Pekan", "Tahun Ini", "Kemarin Sore", "di Kamar Sebelah", "di Halte Bus", "di Lantai Dua",
    "yang Tertinggal", "yang Kembali", "yang Tak Selesai", "Sepanjang Jalan", "di Antara Kita", "Seperti Dulu",
    "di Pelabuhan", "Saat Lampu Padam", "di Musim Hujan", "di Musim Kemarau", "dari Jauh", "di Peron Tiga",
    "Lewat Tengah Malam", "di Tepi Sungai", "untuk Ibu", "untuk Teman Lama", "di Sudut Kafe", "Tanpa Suara",
    "di Lembah", "di Bawah Pohon", "di Jalan Pulang", "Sampai Pagi", "di Ruang Tunggu", "Dua Puluh Tahun",
]

# User names: "<first> <last>".
FIRST_NAMES = [
    "Raka", "Dimas", "Bima", "Arya", "Fajar", "Rizky", "Bayu", "Galih", "Yoga", "Aditya",
    "Reza", "Ilham", "Hafiz", "Naufal", "Fikri", "Rendi", "Andi", "Teguh", "Wahyu", "Gilang",
    "Satria", "Damar", "Kevin", "Bagas", "Rangga", "Ardi", "Fadil", "Haikal", "Iqbal", "Johan",
    "Kurnia", "Luthfi", "Malik", "Nanda", "Oka", "Putra", "Rafi", "Sakti", "Tegar", "Umar",
    "Vino", "Wira", "Yusuf", "Zaki", "Alif", "Bintang", "Candra", "Dafa", "Eko", "Farhan",
    "Gibran", "Hendra", "Irfan", "Jaka", "Krisna", "Lukman", "Miko", "Nico", "Panji", "Rio",
    "Ayu", "Dewi", "Sari", "Putri", "Nadia", "Laras", "Intan", "Citra", "Rina", "Maya",
    "Tari", "Wulan", "Anisa", "Bella", "Dinda", "Fitri", "Gita", "Hana", "Indah", "Jihan",
    "Kirana", "Lestari", "Mega", "Nabila", "Olivia", "Puspa", "Ratna", "Salsa", "Tiara", "Utami",
    "Vina", "Winda", "Yuni", "Zahra", "Alya", "Bunga", "Cahya", "Dian", "Elsa", "Febri",
    "Gendis", "Hesti", "Ira", "Kania", "Lala", "Mira", "Nurul", "Pita", "Rara", "Sinta",
    "Tasya", "Ully", "Vera", "Yasmin", "Zalfa", "Aurel", "Bening", "Della", "Erika", "Fara",
    "Ganis", "Hilda", "Inka", "Jelita", "Kartika", "Lintang", "Mentari", "Nirmala", "Pelangi", "Ranti",
]
LAST_NAMES = [
    "Pratama", "Saputra", "Wibowo", "Santoso", "Hidayat", "Nugroho", "Kurniawan", "Setiawan", "Siregar", "Lubis",
    "Nasution", "Harahap", "Sitompul", "Simanjuntak", "Gultom", "Tambunan", "Pangaribuan", "Hutapea", "Sinaga", "Purba",
    "Wijaya", "Halim", "Gunawan", "Susanto", "Hartono", "Salim", "Tanjung", "Rahman", "Hakim", "Syahputra",
    "Ramadhan", "Firmansyah", "Maulana", "Permana", "Suryadi", "Kusuma", "Wardana", "Utomo", "Prakoso", "Hermawan",
    "Yulianto", "Susilo", "Purnomo", "Sutrisno", "Handoko", "Prasetyo", "Saragih", "Manurung", "Panjaitan", "Napitupulu",
    "Rangkuti", "Daulay", "Batubara", "Pohan", "Matondang", "Pane", "Ritonga", "Dalimunthe", "Hasibuan", "Pulungan",
    "Mahendra", "Wirawan", "Adiputra", "Lesmana", "Anggara", "Darmawan", "Iskandar", "Sanjaya", "Pradipta", "Atmaja",
    "Ardiansyah", "Budiman", "Cahyadi", "Effendi", "Fauzi", "Gautama", "Haryanto", "Irawan", "Junaedi", "Kartono",
    "Latif", "Mulyadi", "Nurdin", "Oktaviani", "Pamungkas", "Rusdi", "Subagyo", "Tirta", "Usman", "Wahyudi",
    "Yudhistira", "Zulkarnain", "Anwar", "Baskoro", "Dharma", "Fitriani", "Hutagalung", "Ismail", "Kencana", "Mardani",
    "Rachmat", "Sembiring", "Tarigan", "Ginting",
]


def _hash(seed: int, kind: str, key: int) -> int:
    h = hashlib.blake2b(f"{seed}:{kind}:{key}".encode(), digest_size=8)
    return int.from_bytes(h.digest(), "big")


def _track_title(i: int) -> str:
    """Index in [0, track_space()) -> title. Two-part titles first, then three-part."""
    n, a, p = len(NOUNS), len(ADJECTIVES), len(PHRASES)
    if i < n * a:
        return f"{NOUNS[i // a]} {ADJECTIVES[i % a]}"
    i -= n * a
    if i < n * p:
        return f"{NOUNS[i // p]} {PHRASES[i % p]}"
    i -= n * p
    return f"{NOUNS[i // (a * p)]} {ADJECTIVES[(i // p) % a]} {PHRASES[i % p]}"


def track_space() -> int:
    n, a, p = len(NOUNS), len(ADJECTIVES), len(PHRASES)
    return n * a + n * p + n * a * p


def _user_name(i: int) -> str:
    return f"{FIRST_NAMES[i // len(LAST_NAMES)]} {LAST_NAMES[i % len(LAST_NAMES)]}"


def user_space() -> int:
    return len(FIRST_NAMES) * len(LAST_NAMES)


def _assign(ids, space: int, seed: int, kind: str) -> dict:
    """Unique slot per id: start at hash(id) and step to the next free slot (sorted ids -> stable)."""
    ids = sorted({int(x) for x in ids})
    if len(ids) > space:
        raise ValueError(f"{len(ids)} {kind} IDs but only {space} distinct names")
    taken, out = set(), {}
    for key in ids:
        slot = _hash(seed, kind, key) % space
        while slot in taken:
            slot = (slot + 1) % space
        taken.add(slot)
        out[key] = slot
    return out


@dataclass
class Aliases:
    tracks: dict = field(default_factory=dict)   # track_id -> title
    users: dict = field(default_factory=dict)    # user_id -> name

    @property
    def enabled(self) -> bool:
        return bool(self.tracks or self.users)

    def track(self, track_id) -> str:
        try:
            return self.tracks.get(int(track_id), "")
        except (TypeError, ValueError):   # toy tracks are letters: no alias
            return ""

    def user(self, user_id) -> str:
        try:
            return self.users.get(int(user_id), "")
        except (TypeError, ValueError):
            return ""


def build_aliases(track_ids, user_ids, seed: int) -> Aliases:
    tracks = {k: _track_title(v) for k, v in _assign(track_ids, track_space(), seed, "track").items()}
    users = {k: _user_name(v) for k, v in _assign(user_ids, user_space(), seed, "user").items()}
    return Aliases(tracks, users)


# Set by TraceService after loading; templates read it through formatting.register.
current = Aliases()
