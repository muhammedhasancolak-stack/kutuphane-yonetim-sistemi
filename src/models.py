"""Kitap, Uye ve OduncKaydi sınıf tanımları."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Kitap:
    id: Optional[int]
    baslik: str
    yazar: str
    tur: Optional[str] = None
    yayin_yili: Optional[int] = None
    isbn: Optional[str] = None
    adet: int = 1

    @classmethod
    def satirdan(cls, satir):
        """Veritabanından gelen bir satırı Kitap nesnesine çevirir."""
        return cls(**dict(satir))


@dataclass
class Uye:
    id: Optional[int]
    ad_soyad: str
    eposta: Optional[str] = None
    telefon: Optional[str] = None
    kayit_tarihi: Optional[str] = None

    @classmethod
    def satirdan(cls, satir):
        return cls(**dict(satir))


@dataclass
class OduncKaydi:
    id: Optional[int]
    kitap_id: int
    uye_id: int
    odunc_tarihi: str
    son_teslim_tarihi: str
    iade_tarihi: Optional[str] = None
    ceza: float = 0.0

    @classmethod
    def satirdan(cls, satir):
        return cls(**dict(satir))
