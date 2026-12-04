"""Senaryo 6: İstanbul'da bir günde gezdirilecek 15 tarihi mekan.

İlk eleman turun başlangıç/bitiş noktasıdır (Ayasofya). Bir isim
OpenStreetMap'te bulunamazsa buradan düzelt ve `python -m src.maps_api`
komutunu yeniden çalıştır.
"""

BASLANGIC = "Ayasofya, Fatih, İstanbul"

MEKANLAR = [
    "Sultanahmet Camii, Fatih, İstanbul",
    "Topkapı Sarayı, Fatih, İstanbul",
    "Yerebatan Sarnıcı, Fatih, İstanbul",
    "Kapalıçarşı, Fatih, İstanbul",
    "Süleymaniye Camii, Fatih, İstanbul",
    "Mısır Çarşısı, Fatih, İstanbul",
    "Galata Kulesi, Beyoğlu, İstanbul",
    "Dolmabahçe Sarayı, Beşiktaş, İstanbul",
    "Ortaköy Camii, Beşiktaş, İstanbul",
    "Rumeli Hisarı, Sarıyer, İstanbul",
    "Beylerbeyi Sarayı, Üsküdar, İstanbul",
    "Kariye Camii, Fatih, İstanbul",
    "Eyüp Sultan Camii, Eyüpsultan, İstanbul",
    "Yedikule Hisarı, Fatih, İstanbul",
]

TUM_NOKTALAR = [BASLANGIC] + MEKANLAR
