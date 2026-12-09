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
| `web/android.html`, `web/pc.html` | halaman aplikasi (tampilan, menu, fitur) untuk pembaruan tampilan tanpa install ulang (mulai v7.4) |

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

## Pembaruan tampilan tanpa install ulang (mulai v7.4)

Bagian `web` di `manifest.json` menunjuk halaman aplikasi terbaru:

```json
"web": {"version": "7.4.1", "minNative": 5, "label": "…",
        "files": {"android": {"path": "web/android.html", "sha256": "…", "bytes": 0},
                  "pc": {"path": "web/pc.html", "sha256": "…", "bytes": 0}}}
```

Aplikasi mengunduh halaman itu kalau `version` lebih baru dari tampilan yang sedang dipakai, mengecek
ukuran dan SHA-256-nya, lalu memakainya saat aplikasi dibuka lagi (atau tombol **Pakai sekarang** di panel
Upload jadwal). `minNative` = versi bagian dalam aplikasi yang dibutuhkan; kalau aplikasi lebih lama,
halaman tidak dipasang dan pengguna diminta update APK/PC. Kalau halaman baru gagal menyala dalam 12 detik,
aplikasi kembali ke tampilan bawaan dan versi itu dilewati. Pengguna juga bisa memilih **Pakai versi bawaan**.
