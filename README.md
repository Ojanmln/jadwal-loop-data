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

## Upload jadwal dari aplikasi (mulai v7.3)

Di menu **Jadwal** ada tombol **Upload jadwal terbaru**. PDF jadwal resmi KAI Commuter yang dipilih
disimpan ke folder `uploads/` memakai token GitHub milik pemilik repo (diisi sendiri di aplikasi,
disimpan di perangkat). Setiap ada PDF baru, GitHub Actions (`.github/workflows/olah-jadwal.yml`)
menjalankan `scripts/olah.py`:

1. PDF format "Jadwal Commuter Line Jabodetabek" dibaca jadi `tt_jbd.json` (lintas yang ada di PDF menggantikan lintas yang sama).
2. Hasilnya dibandingkan dengan `trips.json`: KA baru, KA hilang, dan jam berubah.
3. `manifest.json` dinaikkan versinya, ringkasan ditulis ke `upload_status.json`.

Aplikasi lalu mengunduh data baru otomatis. PDF dengan format lain tetap disimpan tapi belum diolah otomatis.
Penentuan loop untuk KA baru tetap dikerjakan lewat chat dengan Claude.
