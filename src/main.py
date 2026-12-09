"""Programın giriş noktası. Şimdilik konsol menüsü; arayüz türü belli olunca değişecek.

Çalıştırma (proje klasöründeyken):  python -m src.main
"""

from . import database, kitap_servis, odunc_servis, uye_servis


def sayi_al(mesaj, bos_olabilir=False):
    """Kullanıcıdan tam sayı ister; geçersizse tekrar sorar."""
    while True:
        metin = input(mesaj).strip()
        if bos_olabilir and metin == "":
            return None
        try:
            return int(metin)
        except ValueError:
            print("Lütfen bir sayı girin.")


def kitaplari_yazdir(kitaplar):
    if not kitaplar:
        print("Kayıt bulunamadı.")
    for k in kitaplar:
        print(f"[{k.id}] {k.baslik} - {k.yazar} | tür: {k.tur or '-'} | stok: {k.adet}")


def kitap_menusu(baglanti):
    while True:
        print("\n--- KİTAP İŞLEMLERİ ---")
        print("1) Ekle  2) Listele  3) Ara  4) Güncelle (adet)  5) Sil  0) Geri")
        secim = input("Seçim: ").strip()
        try:
            if secim == "1":
                baslik = input("Başlık: ")
                yazar = input("Yazar: ")
                tur = input("Tür (boş geçilebilir): ") or None
                yil = sayi_al("Yayın yılı (boş geçilebilir): ", bos_olabilir=True)
                isbn = input("ISBN (boş geçilebilir): ") or None
                adet = sayi_al("Adet: ")
                kitap_id = kitap_servis.kitap_ekle(baglanti, baslik, yazar, tur, yil, isbn, adet)
                print(f"Kitap eklendi (id: {kitap_id}).")
            elif secim == "2":
                kitaplari_yazdir(kitap_servis.kitaplari_listele(baglanti))
            elif secim == "3":
                kitaplari_yazdir(kitap_servis.kitap_ara(baglanti, input("Aranan: ")))
            elif secim == "4":
                kitap_id = sayi_al("Kitap id: ")
                adet = sayi_al("Yeni adet: ")
                kitap_servis.kitap_guncelle(baglanti, kitap_id, adet=adet)
                print("Güncellendi.")
            elif secim == "5":
                kitap_servis.kitap_sil(baglanti, sayi_al("Silinecek kitap id: "))
                print("Silindi.")
            elif secim == "0":
                return
            else:
                print("Geçersiz seçim.")
        except ValueError as hata:
            print(f"Hata: {hata}")


def uye_menusu(baglanti):
    while True:
        print("\n--- ÜYE İŞLEMLERİ ---")
        print("1) Ekle  2) Listele  3) Geçmiş  4) Sil  0) Geri")
        secim = input("Seçim: ").strip()
        try:
            if secim == "1":
                ad = input("Ad soyad: ")
                eposta = input("E-posta (boş geçilebilir): ") or None
                telefon = input("Telefon (boş geçilebilir): ") or None
                uye_id = uye_servis.uye_ekle(baglanti, ad, eposta, telefon)
                print(f"Üye eklendi (id: {uye_id}).")
            elif secim == "2":
                uyeler = uye_servis.uyeleri_listele(baglanti)
                if not uyeler:
                    print("Kayıt bulunamadı.")
                for u in uyeler:
                    print(f"[{u.id}] {u.ad_soyad} | {u.eposta or '-'} | {u.telefon or '-'}")
            elif secim == "3":
                for k in uye_servis.uye_gecmisi(baglanti, sayi_al("Üye id: ")):
                    durum = f"iade: {k.iade_tarihi}, ceza: {k.ceza} TL" if k.iade_tarihi else "iade edilmedi"
                    print(f"kayıt {k.id} | kitap {k.kitap_id} | {k.odunc_tarihi} -> {k.son_teslim_tarihi} | {durum}")
            elif secim == "4":
                uye_servis.uye_sil(baglanti, sayi_al("Silinecek üye id: "))
                print("Silindi.")
            elif secim == "0":
                return
            else:
                print("Geçersiz seçim.")
        except ValueError as hata:
            print(f"Hata: {hata}")


def odunc_menusu(baglanti):
    while True:
        print("\n--- ÖDÜNÇ / İADE ---")
        print("1) Ödünç ver  2) İade al  3) Aktif ödünçler  4) Geciken kitaplar  0) Geri")
        secim = input("Seçim: ").strip()
        try:
            if secim == "1":
                kitap_id = sayi_al("Kitap id: ")
                uye_id = sayi_al("Üye id: ")
                kayit_id = odunc_servis.odunc_ver(baglanti, kitap_id, uye_id)
                print(f"Ödünç verildi (kayıt id: {kayit_id}).")
            elif secim == "2":
                ceza = odunc_servis.iade_al(baglanti, sayi_al("Ödünç kayıt id: "))
                print("İade alındı." + (f" Gecikme cezası: {ceza} TL" if ceza else ""))
            elif secim == "3":
                for k in odunc_servis.aktif_oduncler(baglanti):
                    print(f"kayıt {k.id} | kitap {k.kitap_id} | üye {k.uye_id} | son teslim: {k.son_teslim_tarihi}")
            elif secim == "4":
                for k in odunc_servis.geciken_kayitlar(baglanti):
                    print(f"kayıt {k.id} | kitap {k.kitap_id} | üye {k.uye_id} | son teslim: {k.son_teslim_tarihi}")
            elif secim == "0":
                return
            else:
                print("Geçersiz seçim.")
        except ValueError as hata:
            print(f"Hata: {hata}")


def main():
    baglanti = database.baglan()
    while True:
        print("\n=== KÜTÜPHANE YÖNETİM SİSTEMİ ===")
        print("1) Kitap işlemleri  2) Üye işlemleri  3) Ödünç / İade  0) Çıkış")
        secim = input("Seçim: ").strip()
        if secim == "1":
            kitap_menusu(baglanti)
        elif secim == "2":
            uye_menusu(baglanti)
        elif secim == "3":
            odunc_menusu(baglanti)
        elif secim == "0":
            print("Görüşmek üzere.")
            baglanti.close()
            return
        else:
            print("Geçersiz seçim.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram kapatıldı.")
