"""SQLite bağlantısı ve tabloların (kitaplar, uyeler, odunc_kayitlari) oluşturulması."""

import sqlite3
from pathlib import Path

# Veritabanı dosyası projenin data/ klasöründe tutulur.
VARSAYILAN_DB = Path(__file__).resolve().parent.parent / "data" / "kutuphane.db"

TABLO_SQL = """
CREATE TABLE IF NOT EXISTS kitaplar (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    baslik      TEXT    NOT NULL,
    yazar       TEXT    NOT NULL,
    tur         TEXT,
    yayin_yili  INTEGER,
    isbn        TEXT    UNIQUE,
    adet        INTEGER NOT NULL DEFAULT 1 CHECK (adet >= 0)
);

CREATE TABLE IF NOT EXISTS uyeler (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    ad_soyad       TEXT NOT NULL,
    eposta         TEXT UNIQUE,
    telefon        TEXT,
    kayit_tarihi   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS odunc_kayitlari (
    id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    kitap_id           INTEGER NOT NULL REFERENCES kitaplar(id),
    uye_id             INTEGER NOT NULL REFERENCES uyeler(id),
    odunc_tarihi       TEXT    NOT NULL,
    son_teslim_tarihi  TEXT    NOT NULL,
    iade_tarihi        TEXT,
    ceza               REAL    NOT NULL DEFAULT 0
);
"""


def baglan(db_yolu=None):
    """Veritabanına bağlanır, tabloları yoksa oluşturur ve bağlantıyı döndürür.

    db_yolu verilmezse data/kutuphane.db kullanılır.
    Testlerde ":memory:" verilirse veritabanı sadece bellekte yaşar.
    """
    if db_yolu is None:
        db_yolu = VARSAYILAN_DB
        Path(db_yolu).parent.mkdir(parents=True, exist_ok=True)

    baglanti = sqlite3.connect(str(db_yolu))
    baglanti.row_factory = sqlite3.Row  # sütunlara isimle erişmek için
    baglanti.execute("PRAGMA foreign_keys = ON")  # ilişkileri denetle
    tablolari_olustur(baglanti)
    return baglanti


def tablolari_olustur(baglanti):
    """Üç tabloyu oluşturur (zaten varsa dokunmaz)."""
    baglanti.executescript(TABLO_SQL)
    baglanti.commit()
