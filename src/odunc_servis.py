"""Ödünç verme, iade alma, stok kontrolü, teslim tarihi takibi ve gecikme cezası hesaplama."""

from datetime import date, timedelta

from .models import OduncKaydi

# Bu iki değer projenin kuralıdır; hocayla konuşup kolayca değiştirilebilir.
ODUNC_SURESI_GUN = 14   # kitap kaç gün ödünç verilir
GUNLUK_CEZA = 2.0       # gecikilen her gün için ceza (TL)


def ceza_hesapla(son_teslim_tarihi, iade_tarihi):
    """Gecikilen gün sayısı x günlük ceza. Zamanında iadede 0 döner.

    Tarihler 'YYYY-MM-DD' metni ya da date nesnesi olabilir.
    """
    son = _tarih(son_teslim_tarihi)
    iade = _tarih(iade_tarihi)
    gecikme = (iade - son).days
    return max(0, gecikme) * GUNLUK_CEZA


def odunc_ver(baglanti, kitap_id, uye_id, bugun=None):
    """Kitabı üyeye ödünç verir ve ödünç kaydının id'sini döndürür.

    Akış diyagramındaki kontroller sırayla yapılır:
    üye kayıtlı mı, kitap var mı ve stokta mı, üyenin geciken kitabı var mı.
    """
    bugun = _tarih(bugun) if bugun else date.today()

    if baglanti.execute("SELECT 1 FROM uyeler WHERE id = ?", (uye_id,)).fetchone() is None:
        raise ValueError("Böyle bir üye yok. Önce üye kaydı oluşturun.")

    kitap = baglanti.execute("SELECT adet FROM kitaplar WHERE id = ?", (kitap_id,)).fetchone()
    if kitap is None:
        raise ValueError("Böyle bir kitap yok.")
    if kitap["adet"] < 1:
        raise ValueError("Bu kitap stokta yok.")

    if uyenin_geciken_kitaplari(baglanti, uye_id, bugun):
        raise ValueError("Üyenin geciken kitabı var. Önce iade edip cezayı ödemeli.")

    son_teslim = bugun + timedelta(days=ODUNC_SURESI_GUN)
    imlec = baglanti.execute(
        "INSERT INTO odunc_kayitlari (kitap_id, uye_id, odunc_tarihi, son_teslim_tarihi) "
        "VALUES (?, ?, ?, ?)",
        (kitap_id, uye_id, bugun.isoformat(), son_teslim.isoformat()),
    )
    baglanti.execute("UPDATE kitaplar SET adet = adet - 1 WHERE id = ?", (kitap_id,))
    baglanti.commit()
    return imlec.lastrowid


def iade_al(baglanti, kayit_id, bugun=None):
    """Ödünç kaydını kapatır, cezayı hesaplar, stoğu 1 artırır. Cezayı döndürür."""
    bugun = _tarih(bugun) if bugun else date.today()

    kayit = baglanti.execute(
        "SELECT * FROM odunc_kayitlari WHERE id = ?", (kayit_id,)
    ).fetchone()
    if kayit is None:
        raise ValueError("Böyle bir ödünç kaydı yok.")
    if kayit["iade_tarihi"] is not None:
        raise ValueError("Bu kitap zaten iade edilmiş.")

    ceza = ceza_hesapla(kayit["son_teslim_tarihi"], bugun)
    baglanti.execute(
        "UPDATE odunc_kayitlari SET iade_tarihi = ?, ceza = ? WHERE id = ?",
        (bugun.isoformat(), ceza, kayit_id),
    )
    baglanti.execute("UPDATE kitaplar SET adet = adet + 1 WHERE id = ?", (kayit["kitap_id"],))
    baglanti.commit()
    return ceza


def aktif_oduncler(baglanti):
    """Henüz iade edilmemiş tüm ödünç kayıtları."""
    satirlar = baglanti.execute(
        "SELECT * FROM odunc_kayitlari WHERE iade_tarihi IS NULL ORDER BY son_teslim_tarihi"
    ).fetchall()
    return [OduncKaydi.satirdan(s) for s in satirlar]


def geciken_kayitlar(baglanti, bugun=None):
    """Son teslim tarihi geçmiş ve hâlâ iade edilmemiş kayıtlar."""
    bugun = _tarih(bugun) if bugun else date.today()
    satirlar = baglanti.execute(
        "SELECT * FROM odunc_kayitlari "
        "WHERE iade_tarihi IS NULL AND son_teslim_tarihi < ? ORDER BY son_teslim_tarihi",
        (bugun.isoformat(),),
    ).fetchall()
    return [OduncKaydi.satirdan(s) for s in satirlar]


def uyenin_geciken_kitaplari(baglanti, uye_id, bugun=None):
    """Belirli bir üyenin geciken kayıtları."""
    return [k for k in geciken_kayitlar(baglanti, bugun) if k.uye_id == uye_id]


def _tarih(deger):
    if isinstance(deger, date):
        return deger
    return date.fromisoformat(deger)
