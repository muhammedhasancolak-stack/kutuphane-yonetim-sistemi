"""Servis katmanı testleri. Çalıştırma (proje klasöründeyken):

    python -m unittest discover -s tests -t .
"""

import unittest
from datetime import date, timedelta

from src import database, kitap_servis, odunc_servis, uye_servis


class TemelTest(unittest.TestCase):
    def setUp(self):
        # Her testte bellekte temiz bir veritabanı açılır, data/ klasörüne dokunulmaz.
        self.db = database.baglan(":memory:")
        self.kitap = kitap_servis.kitap_ekle(self.db, "Suç ve Ceza", "Dostoyevski", adet=1)
        self.uye = uye_servis.uye_ekle(self.db, "Ayşe Yılmaz", "ayse@ornek.com")

    def tearDown(self):
        self.db.close()


class KitapTest(TemelTest):
    def test_ekle_ve_getir(self):
        kitap = kitap_servis.kitap_getir(self.db, self.kitap)
        self.assertEqual(kitap.baslik, "Suç ve Ceza")
        self.assertEqual(kitap.adet, 1)

    def test_bos_baslik_reddedilir(self):
        with self.assertRaises(ValueError):
            kitap_servis.kitap_ekle(self.db, "  ", "Yazar")

    def test_negatif_adet_reddedilir(self):
        with self.assertRaises(ValueError):
            kitap_servis.kitap_ekle(self.db, "Kitap", "Yazar", adet=-1)

    def test_ayni_isbn_reddedilir(self):
        kitap_servis.kitap_ekle(self.db, "A", "X", isbn="111")
        with self.assertRaises(ValueError):
            kitap_servis.kitap_ekle(self.db, "B", "Y", isbn="111")

    def test_arama(self):
        kitap_servis.kitap_ekle(self.db, "Sefiller", "Victor Hugo", tur="Roman")
        self.assertEqual(len(kitap_servis.kitap_ara(self.db, "hugo")), 1)
        self.assertEqual(len(kitap_servis.kitap_ara(self.db, "yok böyle bir şey")), 0)

    def test_guncelle(self):
        kitap_servis.kitap_guncelle(self.db, self.kitap, adet=7, tur="Roman")
        kitap = kitap_servis.kitap_getir(self.db, self.kitap)
        self.assertEqual((kitap.adet, kitap.tur), (7, "Roman"))

    def test_gecersiz_alan_guncellenemez(self):
        with self.assertRaises(ValueError):
            kitap_servis.kitap_guncelle(self.db, self.kitap, id=99)

    def test_sil(self):
        kitap_servis.kitap_sil(self.db, self.kitap)
        self.assertIsNone(kitap_servis.kitap_getir(self.db, self.kitap))

    def test_oduncu_olan_kitap_silinemez(self):
        odunc_servis.odunc_ver(self.db, self.kitap, self.uye)
        with self.assertRaises(ValueError):
            kitap_servis.kitap_sil(self.db, self.kitap)


class UyeTest(TemelTest):
    def test_ekle_ve_getir(self):
        self.assertEqual(uye_servis.uye_getir(self.db, self.uye).ad_soyad, "Ayşe Yılmaz")

    def test_bos_ad_reddedilir(self):
        with self.assertRaises(ValueError):
            uye_servis.uye_ekle(self.db, "")

    def test_ayni_eposta_reddedilir(self):
        with self.assertRaises(ValueError):
            uye_servis.uye_ekle(self.db, "Başka Biri", "ayse@ornek.com")

    def test_guncelle_ve_sil(self):
        uye_servis.uye_guncelle(self.db, self.uye, telefon="555")
        self.assertEqual(uye_servis.uye_getir(self.db, self.uye).telefon, "555")
        uye_servis.uye_sil(self.db, self.uye)
        self.assertIsNone(uye_servis.uye_getir(self.db, self.uye))

    def test_gecmis(self):
        odunc_servis.odunc_ver(self.db, self.kitap, self.uye)
        self.assertEqual(len(uye_servis.uye_gecmisi(self.db, self.uye)), 1)


class OduncTest(TemelTest):
    def stok(self):
        return kitap_servis.kitap_getir(self.db, self.kitap).adet

    def test_odunc_stogu_azaltir(self):
        odunc_servis.odunc_ver(self.db, self.kitap, self.uye)
        self.assertEqual(self.stok(), 0)

    def test_stokta_olmayan_kitap_verilmez(self):
        odunc_servis.odunc_ver(self.db, self.kitap, self.uye)
        ikinci_uye = uye_servis.uye_ekle(self.db, "Mehmet Kaya")
        with self.assertRaises(ValueError):
            odunc_servis.odunc_ver(self.db, self.kitap, ikinci_uye)

    def test_kayitsiz_uye_ve_kitap(self):
        with self.assertRaises(ValueError):
            odunc_servis.odunc_ver(self.db, self.kitap, 999)
        with self.assertRaises(ValueError):
            odunc_servis.odunc_ver(self.db, 999, self.uye)

    def test_son_teslim_tarihi(self):
        bugun = date(2026, 12, 1)
        kayit_id = odunc_servis.odunc_ver(self.db, self.kitap, self.uye, bugun)
        kayit = self.db.execute("SELECT * FROM odunc_kayitlari WHERE id = ?", (kayit_id,)).fetchone()
        beklenen = bugun + timedelta(days=odunc_servis.ODUNC_SURESI_GUN)
        self.assertEqual(kayit["son_teslim_tarihi"], beklenen.isoformat())

    def test_zamaninda_iade_cezasiz(self):
        kayit_id = odunc_servis.odunc_ver(self.db, self.kitap, self.uye, date(2026, 12, 1))
        ceza = odunc_servis.iade_al(self.db, kayit_id, date(2026, 12, 10))
        self.assertEqual(ceza, 0)
        self.assertEqual(self.stok(), 1)

    def test_son_gun_iade_cezasiz(self):
        baslangic = date(2026, 12, 1)
        kayit_id = odunc_servis.odunc_ver(self.db, self.kitap, self.uye, baslangic)
        son_gun = baslangic + timedelta(days=odunc_servis.ODUNC_SURESI_GUN)
        self.assertEqual(odunc_servis.iade_al(self.db, kayit_id, son_gun), 0)

    def test_geciken_iade_ceza_hesaplar(self):
        baslangic = date(2026, 12, 1)
        kayit_id = odunc_servis.odunc_ver(self.db, self.kitap, self.uye, baslangic)
        son_gun = baslangic + timedelta(days=odunc_servis.ODUNC_SURESI_GUN)
        ceza = odunc_servis.iade_al(self.db, kayit_id, son_gun + timedelta(days=5))
        self.assertEqual(ceza, 5 * odunc_servis.GUNLUK_CEZA)
        kayit = self.db.execute("SELECT ceza FROM odunc_kayitlari WHERE id = ?", (kayit_id,)).fetchone()
        self.assertEqual(kayit["ceza"], ceza)

    def test_iki_kez_iade_edilemez(self):
        kayit_id = odunc_servis.odunc_ver(self.db, self.kitap, self.uye)
        odunc_servis.iade_al(self.db, kayit_id)
        with self.assertRaises(ValueError):
            odunc_servis.iade_al(self.db, kayit_id)
        self.assertEqual(self.stok(), 1)  # stok iki kez artmamalı

    def test_geciken_kitabi_olana_yeni_odunc_verilmez(self):
        ikinci_kitap = kitap_servis.kitap_ekle(self.db, "Sefiller", "Victor Hugo", adet=3)
        odunc_servis.odunc_ver(self.db, self.kitap, self.uye, date(2026, 11, 1))
        bugun = date(2026, 12, 20)  # 14 günlük süre dolmuş
        self.assertEqual(len(odunc_servis.geciken_kayitlar(self.db, bugun)), 1)
        with self.assertRaises(ValueError):
            odunc_servis.odunc_ver(self.db, ikinci_kitap, self.uye, bugun)

    def test_olmayan_kayit_iade_edilemez(self):
        with self.assertRaises(ValueError):
            odunc_servis.iade_al(self.db, 999)

    def test_ceza_hesapla_dogrudan(self):
        self.assertEqual(odunc_servis.ceza_hesapla("2026-12-01", "2026-12-01"), 0)
        self.assertEqual(odunc_servis.ceza_hesapla("2026-12-01", "2026-11-25"), 0)
        self.assertEqual(odunc_servis.ceza_hesapla("2026-12-01", "2026-12-04"), 3 * odunc_servis.GUNLUK_CEZA)


if __name__ == "__main__":
    unittest.main()
