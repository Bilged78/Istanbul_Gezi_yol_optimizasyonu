# ACO ile Yol Optimizasyonu – İstanbul Tarihi Mekanlar Gezi Rotası (Senaryo 6)

Bir tur şirketi, İstanbul'da 1 günde **15 tarihi mekanı** gezdirecektir.
Bu proje, turun Ayasofya'dan başlayıp tüm mekanları dolaşarak başlangıca döndüğü **en kısa rotayı**
**Karınca Kolonisi Optimizasyonu (ACO)** ile bulur. Koordinatlar ve gerçek yol mesafeleri **OpenStreetMap** (Nominatim + OSRM) ile alınır.

> **Neden Google Maps değil?** Google Maps API faturalandırma hesabı (kart ve ön ödeme) gerektirdiği için ücretsiz,
> anahtar ve kart gerektirmeyen OpenStreetMap servisleri kullanıldı. Bu yüzden projede gizli API anahtarı yoktur.

## Klasör yapısı
```
aco_yol_optimizasyonu/
├── app.py                 # Streamlit arayüzü
├── aco_istanbul.ipynb     # Adım adım açıklamalı notebook
├── src/
│   ├── lokasyonlar.py     # Başlangıç + 14 tarihi mekan (toplam 15)
│   ├── maps_api.py        # Nominatim (koordinat) + OSRM (driving mesafe matrisi)
│   └── aco.py             # ACO algoritması (+ öz-kontrol testi)
├── data/veri.json         # İndirilen koordinat ve mesafe matrisi (önbellek)
├── requirements.txt
└── .gitignore             # .env, secrets.toml, figure/ hariç tutulur
```

## Kurulum
```bash
pip install -r requirements.txt
```
API anahtarı gerekmez. `.gitignore`, ileride anahtar eklenirse diye `.env` ve `secrets.toml` dosyalarını yine de dışarıda tutar.

## Kullanım
```bash
python -m src.maps_api      # veriyi yeniden indirir -> data/veri.json (repoda hazır geliyor)
streamlit run app.py        # arayüzü açar
```
Arayüzde soldan karınca sayısı, iterasyon sayısı, α, β, buharlaşma oranı (ρ) ve Q ayarlanır;
**Algoritmayı Başlat** ile en kısa rota haritada çizilir, iterasyonlara göre mesafe grafiği gösterilir.
Mesafe (km) veya süre (dk) üzerinden optimizasyon seçilebilir.

## Algoritma
- Her karınca başlangıç noktasından (Ayasofya) başlar, sonraki noktayı `τ^α · η^β` ile orantılı olasılıkla seçer (`η = 1/mesafe`).
- Her iterasyon sonunda feromon `(1-ρ)` oranında buharlaşır, her karınca turuna `Q / tur_uzunluğu` kadar feromon bırakır.
- Tüm iterasyonlar boyunca bulunan en kısa tur sonuç olarak döner.

`python -m src.aco` küçük bir örnekte ACO sonucunu kaba kuvvet (tüm permütasyonlar) ile karşılaştırarak doğrular.
