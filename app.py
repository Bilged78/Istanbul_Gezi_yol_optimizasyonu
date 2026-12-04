"""Streamlit arayüzü: İstanbul tarihi mekanlar gezi rotası (ACO).

Çalıştırma:  streamlit run app.py
"""
import pandas as pd
import pydeck as pdk
import streamlit as st

from src.aco import aco_coz
from src.maps_api import VERI_DOSYASI, veriyi_yukle

st.set_page_config(page_title="ACO İstanbul Gezi Rotası", page_icon="🕌", layout="wide")
st.title("🕌 İstanbul Tarihi Mekanlar – En Kısa Gezi Rotası (Karınca Kolonisi)")
st.caption("Senaryo 6: Tur, Ayasofya'dan başlayıp 15 tarihi mekanı bir günde gezer ve başlangıca döner.")

if not VERI_DOSYASI.exists():
    st.error("Önce `python -m src.maps_api` çalıştırarak OpenStreetMap verisini indir.")
    st.stop()

veri = veriyi_yukle()
noktalar = pd.DataFrame(veri["noktalar"])

# --- Kenar çubuğu: parametreler ---
st.sidebar.header("ACO Parametreleri")
olcut = st.sidebar.radio("Optimize edilecek", ["Mesafe (km)", "Süre (dk)"])
karinca = st.sidebar.slider("Karınca sayısı", 5, 100, 20)
iterasyon = st.sidebar.slider("İterasyon sayısı", 10, 500, 100)
alpha = st.sidebar.slider("α (feromon etkisi)", 0.0, 5.0, 1.0, 0.1)
beta = st.sidebar.slider("β (mesafe etkisi)", 0.0, 10.0, 5.0, 0.5)
rho = st.sidebar.slider("Buharlaşma oranı (ρ)", 0.01, 0.99, 0.5, 0.01)
Q = st.sidebar.number_input("Q (feromon sabiti)", 1.0, 1000.0, 100.0)

with st.expander("📍 Lokasyonlar ve koordinatlar (OpenStreetMap)", expanded=False):
    st.dataframe(noktalar[["ad", "adres", "lat", "lng"]], width="stretch")

if st.sidebar.button("🐜 Algoritmayı Başlat", type="primary"):
    matris = veri["mesafe_km"] if olcut.startswith("Mesafe") else veri["sure_dk"]
    with st.spinner("Karıncalar yol arıyor..."):
        tur, uzunluk, gecmis = aco_coz(matris, karinca, iterasyon, alpha, beta, rho, Q)
    st.session_state["sonuc"] = (tur, uzunluk, gecmis, olcut)

if "sonuc" in st.session_state:
    tur, uzunluk, gecmis, olcut = st.session_state["sonuc"]
    birim = "km" if olcut.startswith("Mesafe") else "dk"
    tam_tur = tur + [tur[0]]  # başlangıca dönüş

    km = sum(veri["mesafe_km"][a][b] for a, b in zip(tam_tur, tam_tur[1:]))
    dk = sum(veri["sure_dk"][a][b] for a, b in zip(tam_tur, tam_tur[1:]))
    c1, c2, c3 = st.columns(3)
    c1.metric("Toplam mesafe", f"{km:.1f} km")
    c2.metric("Tahmini süre", f"{dk:.0f} dk")
    c3.metric("Gezilen mekan", len(tur))

    sol, sag = st.columns([3, 2])
    with sol:
        st.subheader("🗺️ En kısa rota")
        rota = noktalar.iloc[tam_tur]
        yol = [{"path": rota[["lng", "lat"]].values.tolist()}]
        noktalar["sira"] = [str(tur.index(i)) if i else "BAŞLANGIÇ" for i in range(len(noktalar))]
        noktalar["renk"] = [[220, 30, 30] if i == 0 else [30, 120, 220] for i in range(len(noktalar))]
        st.pydeck_chart(pdk.Deck(
            map_style=None,
            initial_view_state=pdk.ViewState(latitude=noktalar.lat.mean(), longitude=noktalar.lng.mean(), zoom=10),
            layers=[
                pdk.Layer("PathLayer", yol, get_path="path", get_color=[0, 160, 80], width_min_pixels=4),
                pdk.Layer("ScatterplotLayer", noktalar, get_position=["lng", "lat"], get_fill_color="renk",
                          get_radius=300, pickable=True),
                pdk.Layer("TextLayer", noktalar, get_position=["lng", "lat"], get_text="sira",
                          get_size=16, get_pixel_offset=[0, -18]),
            ],
            tooltip={"text": "{ad}\nSıra: {sira}"},
        ))
    with sag:
        st.subheader("📉 İterasyonlara göre en kısa " + olcut.split()[0].lower())
        st.line_chart(pd.DataFrame({f"En iyi ({birim})": gecmis}), x_label="İterasyon", y_label=birim)
        st.subheader("Rota sırası")
        st.dataframe(pd.DataFrame({"Sıra": range(len(tam_tur)), "Nokta": noktalar.ad.iloc[tam_tur].values}),
                     hide_index=True, width="stretch")
else:
    st.info("Soldan parametreleri ayarla ve **Algoritmayı Başlat**'a bas.")
