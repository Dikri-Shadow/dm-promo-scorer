"""Penilai pesan DM promosi.

Masukan: teks pesan.
Keluaran: skor risiko spam 0-100, level, alasan per poin, dan contoh perbaikan.
Tanpa dependensi luar, hanya pustaka standar Python.
Contoh data di proyek ini fiktif dan berlabel CONTOH.
"""

import argparse
import json
import re
import sys

PUSHY = [
    "segera",
    "buruan",
    "sekarang juga",
    "hanya hari ini",
    "cuma hari ini",
    "promo minggu ini",
    "minggu ini saja",
    "terakhir",
    "jangan sampai kehabisan",
    "kehabisan",
    "balas sekarang",
    "klik sekarang",
    "promo berakhir",
    "wajib",
    "terbatas",
    "jangan lewatkan",
]

PROMISE = [
    "dijamin",
    "jaminan",
    "pasti naik",
    "orderan naik",
    "pasti laku",
    "100%",
    "terbaik",
    "tanpa gagal",
    "sampai puas",
    "sampe puas",
    "gratis selamanya",
    "cepat kaya",
    "pasti berhasil",
    "dijamin naik",
]

OPTOUT = [
    "abaikan",
    "tidak berminat",
    "tidak apa-apa",
    "tidak apa apa",
    "boleh abaikan",
    "berhenti",
    "stop",
    "unsubscribe",
    "opt out",
]

PERSONAL = [
    "usaha",
    "produk",
    "layanan",
    "toko",
    "katalog",
    "warung",
    "bakery",
    "[nama",
]

LINK_RE = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)


def count_words(text):
    return len(text.split())


def count_links(text):
    return len(LINK_RE.findall(text))


def find_hits(text, phrases):
    low = text.lower()
    hits = [p for p in phrases if p in low]
    # Frasa panjang yang memuat frasa pendek dihitung sekali saja,
    # mis. "jangan sampai kehabisan" tidak dobel dengan "kehabisan",
    # dan "dijamin naik" tidak dobel dengan "dijamin".
    return [p for p in hits if not any(p != q and p in q for q in hits)]


def score_length(words):
    if words <= 30:
        return 0, "panjang wajar, %d kata" % words
    if words <= 60:
        return 10, "cukup panjang, %d kata, potong ke inti tawaran" % words
    if words <= 100:
        return 12, "panjang, %d kata, risiko dibaca sekilas dan terasa spam" % words
    return 15, "sangat panjang, %d kata, potong drastis" % words


def score_pushy(hits):
    n = len(hits)
    if n == 0:
        return 0, "tidak ada kata maksa yang terdeteksi"
    score = min(20, n * 5)
    return score, "kata maksa ditemukan: %s" % ", ".join(hits)


def score_promise(hits):
    n = len(hits)
    if n == 0:
        return 0, "tidak ada janji berlebihan yang terdeteksi"
    score = min(20, n * 7)
    return score, "janji berlebihan ditemukan: %s" % ", ".join(hits)


def score_optout(has_optout):
    if has_optout:
        return 0, "ada opt-out, penerima bisa menolak dengan sopan"
    return 20, "tidak ada opt-out, penerima tidak diberi jalan keluar"


def score_personal(hits):
    n = len(hits)
    if n >= 2:
        return 0, "cukup personal, sinyal spesifik: %s" % ", ".join(hits)
    if n == 1:
        return 10, "kurang personal, hanya satu sinyal spesifik: %s" % hits[0]
    return 15, "generik, tidak ada nama usaha, lokasi, atau detail spesifik"


def score_links(n):
    if n == 0:
        return 0, "tidak ada tautan"
    if n == 1:
        return 3, "1 tautan, masih wajar"
    if n == 2:
        return 7, "2 tautan, mulai terasa promosi massal"
    return 10, "%d tautan, terlalu banyak untuk DM pertama" % n


def level_for(score):
    if score < 30:
        return "RENDAH"
    if score < 60:
        return "SEDANG"
    return "TINGGI"


def contoh_perbaikan():
    return (
        "Permisi Kak [Nama Usaha], saya [Nama] dari [Nama Layanan]. "
        "Saya menawarkan [tawaran singkat yang spesifik]. "
        "Detail paketnya [harga], [waktu pengerjaan], [jumlah revisi]. "
        "Saya tidak bisa menjamin hasil penjualan. "
        "Kalau Kakak tidak berminat, abaikan saja pesan ini, tidak apa-apa. Terima kasih."
    )


def score_message(text):
    if text is None:
        text = ""
    text = text.strip()
    if not text:
        return {
            "skor": 0,
            "level": "RENDAH",
            "jumlah_kata": 0,
            "jumlah_tautan": 0,
            "rincian": [],
            "saran": ["Pesan kosong, isi dulu teks DM yang mau dinilai."],
            "contoh_perbaikan": contoh_perbaikan(),
        }
    words = count_words(text)
    links = count_links(text)
    pushy = find_hits(text, PUSHY)
    promise = find_hits(text, PROMISE)
    optout_hits = find_hits(text, OPTOUT)
    personal = find_hits(text, PERSONAL)

    s_len, r_len = score_length(words)
    s_pushy, r_pushy = score_pushy(pushy)
    s_promise, r_promise = score_promise(promise)
    s_opt, r_opt = score_optout(bool(optout_hits))
    s_personal, r_personal = score_personal(personal)
    s_links, r_links = score_links(links)

    rincian = [
        {"poin": "panjang pesan", "skor": s_len, "maks": 15, "alasan": r_len},
        {"poin": "kata maksa", "skor": s_pushy, "maks": 20, "alasan": r_pushy},
        {"poin": "janji berlebihan", "skor": s_promise, "maks": 20, "alasan": r_promise},
        {"poin": "opt-out", "skor": s_opt, "maks": 20, "alasan": r_opt},
        {"poin": "personal atau generik", "skor": s_personal, "maks": 15, "alasan": r_personal},
        {"poin": "jumlah tautan", "skor": s_links, "maks": 10, "alasan": r_links},
    ]
    total = sum(item["skor"] for item in rincian)
    saran = []
    if s_len > 0:
        saran.append("Potong pesan ke bawah 30 kata, sampaikan satu tawaran saja.")
    if s_pushy > 0:
        saran.append("Hapus kata maksa seperti segera, buruan, dan hanya hari ini.")
    if s_promise > 0:
        saran.append("Hapus janji berlebihan, ganti dengan fakta paket: harga, waktu, revisi.")
    if s_opt > 0:
        saran.append("Tambah opt-out: kalau tidak berminat, abaikan saja, tidak apa-apa.")
    if s_personal > 0:
        saran.append("Tambah detail spesifik: nama usaha, jenis usaha, dan lokasi usaha.")
    if s_links > 3:
        saran.append("Kurangi tautan, cukup 1 tautan contoh yang jelas.")
    if not saran:
        saran.append("Pesan sudah cukup aman, jaga tetap singkat dan sopan.")
    return {
        "skor": total,
        "level": level_for(total),
        "jumlah_kata": words,
        "jumlah_tautan": links,
        "rincian": rincian,
        "saran": saran,
        "contoh_perbaikan": contoh_perbaikan(),
    }


def format_hasil(hasil):
    lines = []
    lines.append("Skor risiko spam: %d/100 (%s)" % (hasil["skor"], hasil["level"]))
    lines.append("Jumlah kata: %d" % hasil["jumlah_kata"])
    lines.append("Jumlah tautan: %d" % hasil["jumlah_tautan"])
    lines.append("Rincian:")
    for item in hasil["rincian"]:
        lines.append("- %s: %d/%d - %s" % (item["poin"], item["skor"], item["maks"], item["alasan"]))
    lines.append("Saran perbaikan:")
    for s in hasil["saran"]:
        lines.append("- %s" % s)
    lines.append("Contoh perbaikan singkat:")
    lines.append(hasil["contoh_perbaikan"])
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Penilai pesan DM promosi")
    parser.add_argument("--text", help="teks pesan yang dinilai")
    parser.add_argument("--file", help="file teks berisi pesan yang dinilai")
    parser.add_argument("--json", action="store_true", help="keluaran JSON")
    args = parser.parse_args(argv)
    if args.text:
        text = args.text
    elif args.file:
        with open(args.file, encoding="utf-8") as f:
            text = f.read()
    else:
        text = sys.stdin.read()
    hasil = score_message(text)
    if args.json:
        print(json.dumps(hasil, ensure_ascii=True, indent=2))
    else:
        print(format_hasil(hasil))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
