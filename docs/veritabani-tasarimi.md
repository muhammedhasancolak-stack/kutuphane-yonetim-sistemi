# Veritabanı Tasarımı (SQLite)

## Tablolar

**kitaplar:** id, baslik, yazar, tur, yayin_yili, isbn, adet (stok)

**uyeler:** id, ad_soyad, eposta, telefon, kayit_tarihi

**odunc_kayitlari:** id, kitap_id, uye_id, odunc_tarihi, son_teslim_tarihi, iade_tarihi, ceza

## İlişkiler

Bir üye birden fazla kitap ödünç alabilir; bir kitap zaman içinde birden fazla üye tarafından ödünç alınabilir. Bu ilişki `odunc_kayitlari` tablosu üzerinden kurulur:

- `odunc_kayitlari.kitap_id` → `kitaplar.id`
- `odunc_kayitlari.uye_id` → `uyeler.id`

## Modül Yapısı

- `src/database.py`: bağlantı ve tabloların oluşturulması
- `src/models.py`: Kitap, Uye, OduncKaydi sınıfları
- `src/kitap_servis.py`: kitap işlemleri
- `src/uye_servis.py`: üye işlemleri
- `src/odunc_servis.py`: ödünç, iade, gecikme cezası
- `src/ai_servis.py`: yapay zeka özellikleri (Hafta 3)
- `src/main.py`: programın giriş noktası
