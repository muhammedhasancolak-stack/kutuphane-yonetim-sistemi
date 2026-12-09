"""Kitap ekleme, silme, güncelleme, listeleme ve arama."""

import sqlite3

from .models import Kitap


def _kontrol(baslik, yazar, adet, yayin_yili):
    if not baslik or not baslik.strip():
        raise ValueError("Kitap başlığı boş olamaz.")
    if not yazar or not yazar.strip():
        raise ValueError("Yazar adı boş olamaz.")
    if adet < 0:
        raise ValueError("Adet negatif olamaz.")
    if yayin_yili is not None and yayin_yili <= 0:
        raise ValueError("Yayın yılı geçerli bir yıl olmalı.")


def kitap_ekle(baglanti, baslik, yazar, tur=None, yayin_yili=None, isbn=None, adet=1):
    """Yeni kitap ekler ve oluşan kitabın id'sini döndürür."""
    _kontrol(baslik, yazar, adet, yayin_yili)
    try:
        imlec = baglanti.execute(
            "INSERT INTO kitaplar (baslik, yazar, tur, yayin_yili, isbn, adet) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (baslik.strip(), yazar.strip(), tur, yayin_yili, isbn or None, adet),
        )
    except sqlite3.IntegrityError:
        raise ValueError("Bu ISBN ile kayıtlı başka bir kitap var.")
    baglanti.commit()
    return imlec.lastrowid


def kitap_getir(baglanti, kitap_id):
    """Id'ye göre kitabı döndürür; yoksa None."""
    satir = baglanti.execute("SELECT * FROM kitaplar WHERE id = ?", (kitap_id,)).fetchone()
    return Kitap.satirdan(satir) if satir else None


def kitaplari_listele(baglanti):
    satirlar = baglanti.execute("SELECT * FROM kitaplar ORDER BY baslik").fetchall()
    return [Kitap.satirdan(s) for s in satirlar]


def kitap_ara(baglanti, aranan):
    """Başlık, yazar veya türde arama yapar (büyük/küçük harf duyarsız)."""
    kalip = f"%{aranan.strip()}%"
    satirlar = baglanti.execute(
        "SELECT * FROM kitaplar "
        "WHERE baslik LIKE ? OR yazar LIKE ? OR tur LIKE ? ORDER BY baslik",
        (kalip, kalip, kalip),
    ).fetchall()
    return [Kitap.satirdan(s) for s in satirlar]


def kitap_guncelle(baglanti, kitap_id, **alanlar):
    """Verilen alanları günceller. Örnek: kitap_guncelle(b, 1, adet=5, tur='Roman')."""
    izinli = {"baslik", "yazar", "tur", "yayin_yili", "isbn", "adet"}
    gecersiz = set(alanlar) - izinli
    if gecersiz:
        raise ValueError(f"Güncellenemeyen alan(lar): {', '.join(sorted(gecersiz))}")
    if not alanlar:
        raise ValueError("Güncellenecek alan verilmedi.")

    mevcut = kitap_getir(baglanti, kitap_id)
    if mevcut is None:
        raise ValueError("Böyle bir kitap yok.")

    yeni = {**vars(mevcut), **alanlar}
    _kontrol(yeni["baslik"], yeni["yazar"], yeni["adet"], yeni["yayin_yili"])

    atama = ", ".join(f"{alan} = ?" for alan in alanlar)
    try:
        baglanti.execute(
            f"UPDATE kitaplar SET {atama} WHERE id = ?", (*alanlar.values(), kitap_id)
        )
    except sqlite3.IntegrityError:
        raise ValueError("Bu ISBN ile kayıtlı başka bir kitap var.")
    baglanti.commit()


def kitap_sil(baglanti, kitap_id):
    """Kitabı siler. Ödünç geçmişi olan kitap silinemez."""
    if kitap_getir(baglanti, kitap_id) is None:
        raise ValueError("Böyle bir kitap yok.")
    kayit = baglanti.execute(
        "SELECT COUNT(*) FROM odunc_kayitlari WHERE kitap_id = ?", (kitap_id,)
    ).fetchone()[0]
    if kayit:
        raise ValueError("Bu kitabın ödünç kaydı var, silinemez.")
    baglanti.execute("DELETE FROM kitaplar WHERE id = ?", (kitap_id,))
    baglanti.commit()
