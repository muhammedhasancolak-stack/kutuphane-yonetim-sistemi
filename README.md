# Kütüphane Yönetim Sistemi

Yapay Zeka ile Programlama (Python) dersi proje ödevi. Python ve SQLite kullanan, yapay zeka destekli özellikler içeren bir kütüphane yönetim sistemidir. Arayüz türü (web veya uygulama) henüz kesinleşmemiştir.

## Özellikler

- Kitap ekleme, silme, güncelleme, listeleme ve arama
- Üye kaydı ve üye yönetimi
- Kitap ödünç verme ve iade alma
- Teslim tarihi takibi ve gecikme cezası hesaplama
- Raporlar: en çok okunan kitaplar, aktif üyeler, geciken kitaplar
- Yapay zeka: kitap önerisi, akıllı arama, popülerlik analizi

## Klasör Yapısı

- docs/ : proje planı ve dokümanlar
- src/ : Python kodları
- data/ : SQLite veritabanı dosyası
- tests/ : test senaryoları

## Kurulum ve Çalıştırma

```
python -m venv venv
venv\Scripts\activate          (Windows)
python -m src.main             (programı başlatır)
python -m unittest discover -s tests -t .    (testleri çalıştırır)
```

Şimdilik sadece Python standart kütüphanesi kullanılıyor, ek paket kurmaya gerek yok.

## 4 Haftalık Plan

### Hafta 1: Analiz, Tasarım ve Ortam Kurulumu

Analiz

- [ ] Ödev gereksinimlerini netleştir
- [ ] Hocayla kapsam ve arayüz kararını görüş
- [x] Modülleri ve özellikleri listele

Tasarım

- [x] Akış diyagramlarını hazırla
- [x] Veritabanı tablolarını ve ilişkileri tasarla
- [x] Proje klasör yapısını oluştur

Ortam kurulumu

- [ ] Python ve gerekli kütüphaneleri kur
- [ ] Sanal ortam (venv) oluştur
- [x] GitHub reposunu aç

### Hafta 2: Veritabanı ve Temel Modüller

- [x] SQLite veritabanı ve tabloların oluşturulması
- [x] Temel CRUD (ekle, oku, güncelle, sil) fonksiyonları
- [x] Kitap modülü
- [x] Üye modülü
- [x] Ödünç/iade modülü
- [x] Gecikme ve ceza hesaplama

### Hafta 3: Yapay Zeka Modülü ve Arayüz

- [ ] Örnek veri seti hazırlama
- [ ] Öneri sistemi geliştirme
- [ ] Akıllı arama ve popülerlik analizi
- [ ] Seçilen arayüz türüne göre ekranların geliştirilmesi
- [ ] Modüllerin arayüze bağlanması

### Hafta 4: Test, Dokümantasyon ve Teslim

- [ ] Her modül için test senaryoları (geçersiz giriş, stokta olmayan kitap, geciken iade vb.)
- [ ] Hataların düzeltilmesi
- [ ] Kod yorumları ve README
- [ ] Proje raporu ve sunum hazırlığı
- [ ] Hocaya teslim / sunum
