# jadwal-loop-data

Data jadwal untuk aplikasi **Jadwal per Loop** (Android & Windows, mulai v7.1).
Aplikasi mengecek `manifest.json` saat dibuka. Kalau `version` lebih baru, data diunduh
dan dipakai saat aplikasi dibuka lagi, tanpa install ulang.

| File | Isi |
|---|---|
| `manifest.json` | versi data (`YYYY.MM.DD.NN`), label, versi aplikasi minimal, ukuran tiap file |
| `trips.json` | semua perka per loop (Commuter Line, LRT, MRT, Whoosh, KA Lokal) |
| `sarana.json` | alokasi sarana per loop / daftar rangkaian |
| `tt_jbd.json` | tabel jadwal resmi Commuter Line Jabodetabek per stasiun (menu Jadwal) |

Setiap file dicek formatnya oleh aplikasi sebelum dipakai; data yang rusak diabaikan.
