import unittest
from scorer import score_message, contoh_perbaikan, find_hits, PUSHY, PROMISE
BAIK="Permisi Kak [Nama Usaha], saya [Nama] menawarkan katalog toko. Kalau tidak berminat, abaikan saja, tidak apa-apa."
SPAM="Buruan promo hanya hari ini, dijamin orderan naik 100% pasti laku, klik sekarang jangan sampai kehabisan, terbatas untuk semua usaha yang mau cepat kaya tanpa gagal sama sekali minggu ini saja"
class T(unittest.TestCase):
    def test_baik_rendah(self): self.assertLess(score_message(BAIK)["skor"],30)
    def test_spam_tinggi(self): self.assertGreaterEqual(score_message(SPAM)["skor"],60)
    def test_kata_maksa(self):
        r=score_message("buruan segera sekarang juga"); self.assertGreater(r["rincian"][1]["skor"],0)
    def test_janji(self):
        r=score_message("dijamin pasti laku"); self.assertGreater(r["rincian"][2]["skor"],0)
    def test_optout(self):
        self.assertEqual(score_message(BAIK)["rincian"][3]["skor"],0)
        self.assertEqual(score_message("halo kak")["rincian"][3]["skor"],20)
    def test_tautan(self):
        r=score_message("a https://contoh.invalid/1 https://contoh.invalid/2 https://contoh.invalid/3"); self.assertEqual(r["jumlah_tautan"],3)
    def test_panjang(self):
        r=score_message("kata "*120); self.assertEqual(r["rincian"][0]["skor"],15)
    def test_generik(self):
        self.assertEqual(score_message("halo kak, ada penawaran")["rincian"][4]["skor"],15)
    def test_kosong(self): self.assertEqual(score_message("")["skor"],0)
    def test_perbaikan_aman(self): self.assertLess(score_message(contoh_perbaikan())["skor"],30)
    def test_total_rincian(self):
        r=score_message(SPAM); self.assertEqual(r["skor"],sum(i["skor"] for i in r["rincian"]))
    def test_frasa_tumpang_tindih_tidak_dobel(self):
        # satu ungkapan yang memuat frasa pendek dihitung satu hit saja
        self.assertEqual(find_hits("jangan sampai kehabisan", PUSHY), ["jangan sampai kehabisan"])
        self.assertEqual(find_hits("dijamin naik", PROMISE), ["dijamin naik"])
        self.assertEqual(score_message("jangan sampai kehabisan")["rincian"][1]["skor"],5)
        self.assertEqual(score_message("dijamin naik")["rincian"][2]["skor"],7)
    def test_frasa_beda_tetap_dihitung(self):
        self.assertEqual(score_message("buruan segera")["rincian"][1]["skor"],10)
if __name__=="__main__": unittest.main()
