"""Üye ekleme, silme, güncelleme ve üye geçmişini görüntüleme."""

import sqlite3
from datetime import date

from .models import OduncKaydi, Uye


def _kontrol(ad_soyad):
    if not ad_soyad or not ad_soyad.strip():
        raise ValueError("Ad soyad boş olamaz.")


def uye_ekle(baglanti, ad_soyad, eposta=None, telefon=None, kayit_tarihi=None):
    """Yeni üye ekler ve üyenin id'sini döndürür."""
    _kontrol(ad_soyad)
    kayit_tarihi = kayit_tarihi or date.today().isoformat()
    try:
        imlec = baglanti.execute(
            "INSERT INTO uyeler (ad_soyad, eposta, telefon, kayit_tarihi) VALUES (?, ?, ?, ?)",
            (ad_soyad.strip(), eposta or None, telefon, kayit_tarihi),
        )
    except sqlite3.IntegrityError:
        raise ValueError("Bu e-posta ile kayıtlı başka bir üye var.")
    baglanti.commit()
    return imlec.lastrowid


def uye_getir(baglanti, uye_id):
    satir = baglanti.execute("SELECT * FROM uyeler WHERE id = ?", (uye_id,)).fetchone()
    return Uye.satirdan(satir) if satir else None


def uyeleri_listele(baglanti):
    satirlar = baglanti.execute("SELECT * FROM uyeler ORDER BY ad_soyad").fetchall()
    return [Uye.satirdan(s) for s in satirlar]


def uye_guncelle(baglanti, uye_id, **alanlar):
    """Verilen alanları günceller. Örnek: uye_guncelle(b, 1, telefon='555 111 22 33')."""
    izinli = {"ad_soyad", "eposta", "telefon"}
    gecersiz = set(alanlar) - izinli
    if gecersiz:
        raise ValueError(f"Güncellenemeyen alan(lar): {', '.join(sorted(gecersiz))}")
    if not alanlar:
        raise ValueError("Güncellenecek alan verilmedi.")
    if uye_getir(baglanti, uye_id) is None:
        raise ValueError("Böyle bir üye yok.")
    if "ad_soyad" in alanlar:
        _kontrol(alanlar["ad_soyad"])

    atama = ", ".join(f"{alan} = ?" for alan in alanlar)
    try:
        baglanti.execute(
            f"UPDATE uyeler SET {atama} WHERE id = ?", (*alanlar.values(), uye_id)
        )
    except sqlite3.IntegrityError:
        raise ValueError("Bu e-posta ile kayıtlı başka bir üye var.")
    baglanti.commit()


def uye_sil(baglanti, uye_id):
    """Üyeyi siler. Ödünç geçmişi olan üye silinemez."""
    if uye_getir(baglanti, uye_id) is None:
        raise ValueError("Böyle bir üye yok.")
    kayit = baglanti.execute(
        "SELECT COUNT(*) FROM odunc_kayitlari WHERE uye_id = ?", (uye_id,)
    ).fetchone()[0]
    if kayit:
        raise ValueError("Bu üyenin ödünç kaydı var, silinemez.")
    baglanti.execute("DELETE FROM uyeler WHERE id = ?", (uye_id,))
    baglanti.commit()


def uye_gecmisi(baglanti, uye_id):
    """Üyenin tüm ödünç kayıtlarını (yeniden eskiye) döndürür."""
    if uye_getir(baglanti, uye_id) is None:
        raise ValueError("Böyle bir üye yok.")
    satirlar = baglanti.execute(
        "SELECT * FROM odunc_kayitlari WHERE uye_id = ? ORDER BY odunc_tarihi DESC, id DESC",
        (uye_id,),
    ).fetchall()
    return [OduncKaydi.satirdan(s) for s in satirlar]
