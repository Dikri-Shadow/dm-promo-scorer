# DM Promo Scorer

Pesan DM promosi sering terasa spam karena terlalu panjang, memaksa, janji berlebihan, tanpa opt-out, generik, dan terlalu banyak tautan. Alat ini memberi skor risiko spam 0-100 yang bisa dijelaskan per poin, plus saran konkret dan contoh perbaikan singkat, supaya pengirim bisa memperbaiki pesan sebelum dikirim.

Hanya pustaka standar Python 3, tanpa dependensi.

## Pakai

```bash
python3 scorer.py --text "Permisi Kak, saya menawarkan katalog toko. Kalau tidak berminat, abaikan saja."
python3 scorer.py --text "isi pesan" --json
echo "isi pesan" | python3 scorer.py
python3 -m unittest test_scorer.py -v
```

Contoh di `examples.json` fiktif berlabel CONTOH, contoh perbaikan memakai placeholder seperti `[Nama Usaha]` dan `[harga]`.

Frasa yang tumpang tindih dihitung sekali: "jangan sampai kehabisan" satu hit kata maksa, bukan dobel dengan "kehabisan"; begitu juga "dijamin naik" tidak dobel dengan "dijamin".

## Batas

Skor ini heuristik kata dan panjang pesan, bukan jaminan pesan diterima atau tidak dianggap spam oleh platform. Tetap kirim personal, satu-satu, dan berhenti kalau ditolak.

Dikembangkan bersama tim agen pemilik. Lisensi MIT.
