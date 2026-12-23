# Studio Air Mancur — file pembaruan

Folder ini dipakai aplikasi PC **Studio Air Mancur** (v4.0 ke atas) untuk memperbarui tampilan dan fitur tanpa install ulang.
Tiap kali dibuka, aplikasi mengecek `manifest.json`; kalau versinya lebih baru, `web/index.html` diunduh, dicek sha256-nya, lalu dipasang.

Folder ini terpisah dari data Railoop dan tidak memicu workflow `olah-jadwal` (yang hanya jalan untuk `uploads/**`).
