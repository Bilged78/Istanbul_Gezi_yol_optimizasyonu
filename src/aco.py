"""Karınca Kolonisi Optimizasyonu (ACO) ile Gezgin Satıcı Problemi (TSP) çözümü.

Olasılık kuralı:  P(i->j) = (tau_ij^alpha * eta_ij^beta) / toplam
  tau = feromon miktarı, eta = 1 / mesafe (sezgisel bilgi)
Feromon güncellemesi:  tau = (1 - rho) * tau + sum(Q / tur_uzunlugu)
"""
import numpy as np


def tur_uzunlugu(tur, mesafe):
    """Turun toplam uzunluğu (son noktadan başlangıca dönüş dahil)."""
    return sum(mesafe[tur[i], tur[(i + 1) % len(tur)]] for i in range(len(tur)))


def aco_coz(mesafe, karinca_sayisi=20, iterasyon=100, alpha=1.0, beta=5.0,
            buharlasma=0.5, Q=100.0, baslangic=0, seed=None):
    """En kısa turu bulur.

    Döndürür: (en_iyi_tur, en_iyi_uzunluk, her_iterasyondaki_en_iyi_uzunluk)
    """
    rng = np.random.default_rng(seed)
    mesafe = np.asarray(mesafe, dtype=float)
    n = len(mesafe)

    # Sıfıra bölmeyi önlemek için köşegen ve 0 mesafeler küçük bir değer alır
    guvenli = np.where(mesafe > 0, mesafe, 1e-10)
    eta = 1.0 / guvenli                     # sezgisel bilgi: yakın olan daha cazip
    tau = np.ones((n, n))                   # başlangıç feromonu

    en_iyi_tur, en_iyi_uzunluk = None, np.inf
    gecmis = []

    for _ in range(iterasyon):
        turlar = []
        for _ in range(karinca_sayisi):
            tur = [baslangic]
            ziyaret = np.zeros(n, dtype=bool)
            ziyaret[baslangic] = True
            # Karınca tüm noktaları dolaşana kadar olasılığa göre sonraki noktayı seçer
            for _ in range(n - 1):
                i = tur[-1]
                cekicilik = (tau[i] ** alpha) * (eta[i] ** beta)
                cekicilik[ziyaret] = 0
                olasilik = cekicilik / cekicilik.sum()
                j = rng.choice(n, p=olasilik)
                tur.append(j)
                ziyaret[j] = True
            turlar.append((tur, tur_uzunlugu(tur, mesafe)))

        # Buharlaşma: eski feromonların bir kısmı yok olur
        tau *= (1 - buharlasma)
        # Her karınca, kısa turlara daha fazla feromon bırakır
        for tur, uzunluk in turlar:
            for k in range(n):
                a, b = tur[k], tur[(k + 1) % n]
                tau[a, b] += Q / uzunluk
            if uzunluk < en_iyi_uzunluk:
                en_iyi_tur, en_iyi_uzunluk = tur, uzunluk

        gecmis.append(en_iyi_uzunluk)

    return [int(x) for x in en_iyi_tur], float(en_iyi_uzunluk), gecmis


if __name__ == "__main__":
    # Öz-kontrol: küçük rastgele örnekte kaba kuvvetle bulunan optimumu yakalamalı
    from itertools import permutations
    rng = np.random.default_rng(0)
    p = rng.random((7, 2))
    m = np.linalg.norm(p[:, None] - p[None], axis=2)
    optimum = min(tur_uzunlugu([0, *t], m) for t in permutations(range(1, 7)))
    tur, uzunluk, gecmis = aco_coz(m, iterasyon=50, seed=1)
    assert sorted(tur) == list(range(7)) and tur[0] == 0
    assert abs(uzunluk - optimum) < 1e-9, (uzunluk, optimum)
    assert all(a >= b for a, b in zip(gecmis, gecmis[1:]))
    print("ACO öz-kontrol geçti:", round(uzunluk, 4))
