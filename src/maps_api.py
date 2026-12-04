"""OpenStreetMap ile koordinat (Nominatim) ve araç yol mesafesi (OSRM) alır.

Google Maps API faturalandırma (kart/ön ödeme) gerektirdiği için ücretsiz ve anahtarsız OpenStreetMap
servisleri kullanıldı. Sonuçlar data/veri.json dosyasına kaydedilir; böylece
servisler her çalıştırmada tekrar çağrılmaz.

Çalıştırma:  python -m src.maps_api
"""
import json
import time
from pathlib import Path

import requests

from src.lokasyonlar import TUM_NOKTALAR

VERI_DOSYASI = Path(__file__).resolve().parent.parent / "data" / "veri.json"
NOMINATIM = "https://nominatim.openstreetmap.org/search"
OSRM = "https://router.project-osrm.org/table/v1/driving/"
# Nominatim kuralı: istemci kendini User-Agent ile tanıtmalı
BASLIK = {"User-Agent": "aco-yol-optimizasyonu-odev"}


def istek(url, params, deneme=5):
    """Ücretsiz servisler yoğunken 503/429 verebilir; birkaç saniye bekleyip tekrar dener."""
    for i in range(deneme):
        cevap = requests.get(url, params=params, headers=BASLIK, timeout=60)
        if cevap.status_code not in (429, 503):
            cevap.raise_for_status()
            return cevap.json()
        time.sleep(5 * (i + 1))
    cevap.raise_for_status()


def koordinatlari_al(adresler):
    """Her adres için (ad, adres, lat, lng) döndürür."""
    sonuc = []
    for adres in adresler:
        bulunan = istek(NOMINATIM, {"q": adres, "format": "json", "limit": 1, "countrycodes": "tr"})
        if not bulunan:
            raise ValueError(f"Adres bulunamadı: {adres} -> src/lokasyonlar.py içinde düzelt")
        lat, lng = float(bulunan[0]["lat"]), float(bulunan[0]["lon"])
        sonuc.append({"ad": adres.split(",")[0], "adres": bulunan[0]["display_name"], "lat": lat, "lng": lng})
        print(f"✓ {adres} -> {lat:.5f}, {lng:.5f}")
        time.sleep(1)  # Nominatim saniyede en fazla 1 istek kabul eder
    return sonuc


def mesafe_matrisi_al(noktalar):
    """Araçla yol mesafesi (km) ve süre (dk) matrisi, tek istekte."""
    koordinatlar = ";".join(f"{n['lng']},{n['lat']}" for n in noktalar)  # OSRM sırası: boylam,enlem
    veri = istek(OSRM + koordinatlar, {"annotations": "distance,duration"})
    if veri.get("code") != "Ok":
        raise RuntimeError(f"OSRM hatası: {veri}")
    mesafe = [[d / 1000 for d in satir] for satir in veri["distances"]]
    sure = [[s / 60 for s in satir] for satir in veri["durations"]]
    return mesafe, sure


def veriyi_yukle():
    with open(VERI_DOSYASI, encoding="utf-8") as f:
        return json.load(f)


if __name__ == "__main__":
    noktalar = koordinatlari_al(TUM_NOKTALAR)
    mesafe, sure = mesafe_matrisi_al(noktalar)
    VERI_DOSYASI.parent.mkdir(exist_ok=True)
    with open(VERI_DOSYASI, "w", encoding="utf-8") as f:
        json.dump({"noktalar": noktalar, "mesafe_km": mesafe, "sure_dk": sure}, f, ensure_ascii=False, indent=2)
    print(f"Kaydedildi: {VERI_DOSYASI}")
