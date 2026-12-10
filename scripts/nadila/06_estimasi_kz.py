"""
NADILA 06 - Perkiraan difusivitas vertikal Kz yang diperlukan untuk menjelaskan
pengikisan ekstrem salinitas dari hulu (Banda) ke hilir (Sawu).

Model sederhana (difusi 1-D pada massa air yang terbawa arus):
  Anomali ekstrem salinitas dianggap satu "punuk" setebal h. Difusi vertikal
  meluruhkan amplitudonya secara eksponensial:
        A_hilir = A_hulu * exp( -Kz * m^2 * tau ),   m = pi / h
  sehingga
        Kz = ln(A_hulu / A_hilir) * h^2 / (pi^2 * tau)
  tau  = waktu tempuh = L / U
  L    = panjang jalur (titik-titik di config.yaml -> kz.jalur_banda_sawu)
  U    = kecepatan rata-rata lapisan tempat ekstrem itu berada, DARI DATA
         (transpor lapisan / luas penampang Ombai, script 04)
  A    = selisih salinitas ekstrem terhadap garis latar linier yang menghubungkan
         salinitas di kedua ujung jendela kedalaman
  h    = lebar punuk pada setengah amplitudo (di hulu)
Juga dihitung skala kasar Kz ~ h^2 / tau (tanpa faktor peluruhan) dan uji
kepekaan (U dan h diubah +-50%).

Dihitung untuk dua sumber profil: GLORYS (semua leg) dan rata-rata profil Argo
(hanya leg yang kedua kotaknya punya profil Argo; kolom sumber_data).

Leg tambahan Pasifik -> Banda memakai kecepatan ASUMSI dari config.yaml
(bukan dari data kelompok) - sebutkan sumbernya di laporan.

Bandingkan hasil dengan nilai Kz dari literatur yang BENAR-BENAR kalian baca
(cek angkanya langsung di paper; referensi salah kutip = -10 poin).

Hasil: data/derived/nadila/estimasi_kz.csv, kepekaan_kz.csv ; figures/nadila/06
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import k19  # noqa: E402

c = k19.cfg()
D = k19.DERIVED / "nadila"
F = k19.FIG / "nadila"
k19.judul("NADILA 06 - Estimasi Kz")
prof = pd.read_csv(D / "profil_rerata_kotak.csv")
prof = prof[prof.musim == "semua"]
f_pa = D / "profil_rerata_argo.csv"
prof_argo = pd.read_csv(f_pa) if f_pa.exists() else pd.DataFrame(columns=prof.columns)
SUMBER = [("GLORYS", prof), ("Argo", prof_argo)]
st_path = D / "transpor_ombai_statistik.csv"
st = pd.read_csv(st_path) if st_path.exists() else None


def anomali_ekstrem(g, jendela, jenis):
    """Kembalikan (A, kedalaman ekstrem, h, profil anomali) dalam jendela."""
    w = g[(g.depth >= jendela[0]) & (g.depth <= jendela[1])].sort_values("depth")
    if len(w) < 4:
        return np.nan, np.nan, np.nan, None
    z, s = w.depth.values, w.sal.values
    latar = s[0] + (s[-1] - s[0]) * (z - z[0]) / (z[-1] - z[0])
    an = s - latar if jenis == "S_maks" else latar - s       # positif = punuk
    i = int(np.argmax(an))
    A = an[i]
    if A <= 0:
        return 0.0, z[i], np.nan, (z, an)
    zf = np.linspace(z[0], z[-1], 500)
    af = np.interp(zf, z, an)
    atas = zf[af >= A / 2]
    h = atas.max() - atas.min() if len(atas) > 1 else np.nan
    return A, z[i], h, (z, an)


def kecepatan_lapisan(z_ekstrem):
    if st is None:
        return np.nan, "tidak ada (jalankan script 04)"
    for _, r in st.iterrows():
        if str(r.besaran).startswith("lapisan_"):
            z0, z1 = [float(v.replace("m", "")) for v in r.besaran.split("_")[1:3]]
            if z0 <= z_ekstrem < z1:
                return float(r.kecepatan_rata2_m_per_s), f"Ombai {r.besaran} (GLORYS)"
    return np.nan, "lapisan tidak ditemukan"


hasil, kepekaan, anom = [], [], {}
legs = [("banda", "sawu", "jalur_banda_sawu", None),
        ("pasifik", "banda", "jalur_pasifik_banda", c["kz"]["kecepatan_asumsi_pasifik_banda"])]
for (sumber_data, pf), (hulu, hilir, kunci_jalur, U_asumsi) in [(a, b) for a in SUMBER for b in legs]:
    gu, gd = pf[pf.kotak == hulu], pf[pf.kotak == hilir]
    if gu.empty or gd.empty:
        if sumber_data == "Argo":
            print(f"   Argo: kotak {hulu if gu.empty else hilir} tanpa profil -> leg {hulu}->{hilir} dilewati")
        continue
    L = k19.jarak_km(c["kz"][kunci_jalur]) * 1000.0
    for jenis, jendela in [("S_maks", c["kz"]["jendela_smaks"]), ("S_min", c["kz"]["jendela_smin"])]:
        Au, zu, hu, pu = anomali_ekstrem(gu, jendela, jenis)
        Ad, zd, hd, pd_ = anomali_ekstrem(gd, jendela, jenis)
        anom[(sumber_data, hulu, jenis)], anom[(sumber_data, hilir, jenis)] = pu, pd_
        if U_asumsi is None:
            U, sumber_U = kecepatan_lapisan(zu)
        else:
            U, sumber_U = U_asumsi, "ASUMSI config.yaml"
        tau = L / U if U and U > 0 else np.nan
        if Au > 0 and Ad > 0 and Ad < Au:
            Kz = np.log(Au / Ad) * hu ** 2 / (np.pi ** 2 * tau)
            ket = "punuk terkikis"
        elif Au > 0 and Ad <= 0:
            Kz, ket = np.nan, "punuk hilang di hilir -> Kz minimal >= nilai dgn A_hilir kecil"
        else:
            Kz, ket = np.nan, "tidak terkikis/tidak ada punuk di hulu"
        Kz_skala = hu ** 2 / tau if tau == tau else np.nan
        hasil.append(dict(sumber_data=sumber_data, leg=f"{hulu}->{hilir}", ekstrem=jenis,
                          A_hulu_psu=round(Au, 4), A_hilir_psu=round(Ad, 4),
                          z_ekstrem_hulu_m=zu, z_ekstrem_hilir_m=zd,
                          h_hulu_m=round(hu, 1) if hu == hu else np.nan,
                          L_km=round(L / 1000, 1), U_m_per_s=round(U, 4) if U == U else np.nan,
                          sumber_U=sumber_U, tau_hari=round(tau / 86400, 1) if tau == tau else np.nan,
                          Kz_m2_per_s=Kz, Kz_skala_h2_per_tau=Kz_skala, keterangan=ket))
        if Kz == Kz:
            for fU in [0.5, 1, 1.5]:
                for fh in [0.7, 1, 1.3]:
                    kepekaan.append(dict(sumber_data=sumber_data, leg=f"{hulu}->{hilir}",
                                         ekstrem=jenis, faktor_U=fU,
                                         faktor_h=fh,
                                         Kz_m2_per_s=np.log(Au / Ad) * (fh * hu) ** 2 /
                                         (np.pi ** 2 * L / (fU * U))))
h = pd.DataFrame(hasil)
h.to_csv(D / "estimasi_kz.csv", index=False)
pd.DataFrame(kepekaan).to_csv(D / "kepekaan_kz.csv", index=False)
with pd.option_context("display.float_format", "{:.3g}".format, "display.width", 200):
    print(h.drop(columns=["sumber_U"]).to_string(index=False))
    if kepekaan:
        kp = pd.DataFrame(kepekaan)
        print("\nRentang Kz dari uji kepekaan (U +-50%, h +-30%):")
        print(kp.groupby(["sumber_data", "leg", "ekstrem"]).Kz_m2_per_s.agg(["min", "max"]).to_string())

# Gambar 06: profil anomali di jendela
WARNA = {"pasifik": "tab:green", "banda": "tab:orange", "sawu": "tab:blue"}
fig, axs = plt.subplots(1, 2, figsize=(13, 6))
for ax, jenis in zip(axs, ["S_maks", "S_min"]):
    for kt in WARNA:
        for sb, gaya in [("GLORYS", "o-"), ("Argo", "s--")]:
            p = anom.get((sb, kt, jenis))
            if p is not None:
                ax.plot(p[1], p[0], gaya, color=WARNA[kt], ms=4,
                        label=f"{c['kotak_ts'][kt]['label']} ({sb})")
    ax.axvline(0, color="k", lw=0.5)
    ax.invert_yaxis()
    ax.set_xlabel("Anomali terhadap garis latar (psu)")
    ax.set_title(f"Punuk {'salinitas maksimum' if jenis == 'S_maks' else 'salinitas minimum (dibalik)'}")
    ax.grid(alpha=0.3)
axs[0].set_ylabel("Kedalaman (m)")
axs[0].legend(fontsize=7)
k19.simpan_fig(fig, F / "06_anomali_ekstrem_salinitas_kz.png", "CMEMS GLORYS12; olahan Kelompok 19")
print("\nSelesai NADILA 06.")
