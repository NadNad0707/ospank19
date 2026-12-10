"""
NADILA 05 - Diagram T-S: pintu masuk Pasifik vs Laut Banda (hulu) vs Laut Sawu (hilir)
dari GLORYS bulanan (profil rata-rata kotak) + titik profil Argo (dan WOD jika ada).

Langkah:
  1. Tiap file GLORYS bulanan: rata-rata kotak (berbobot cos lintang) untuk
     thetao (suhu potensial) & so (salinitas) -> profil per bulan.
  2. Profil rata-rata seluruh periode, JJA (musim timur) dan DJF (musim barat).
  3. Argo: suhu in situ diubah ke suhu potensial (TEOS-10, paket gsw);
     tekanan (dbar) ~ kedalaman (m).
  4. Ekstrem salinitas: maksimum di jendela atas & minimum di jendela menengah
     (config.yaml -> kz), dipakai juga oleh script 06 untuk Kz.

Hasil: data/derived/nadila/profil_rerata_kotak.csv, ekstrem_salinitas.csv,
       argo_profil_kotak.csv ; figures/nadila/04-05
"""
import sys
from pathlib import Path

import gsw
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import xarray as xr  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import k19  # noqa: E402

c = k19.cfg()
D = k19.DERIVED / "nadila"
F = k19.FIG / "nadila"
k19.pastikan(D, F)
WARNA = {"pasifik": "tab:green", "banda": "tab:orange", "sawu": "tab:blue"}
k19.judul("NADILA 05 - Diagram T-S hulu vs hilir")

# ---------------- 1-2. profil GLORYS ----------------
f_prof = D / "profil_rerata_kotak.csv"
baris = []
for kt, isi in c["kotak_ts"].items():
    pola = "glorys_pasifik_*.nc" if kt == "pasifik" else "glorys_utama_*.nc"
    files = sorted((k19.RAW / "glorys").glob(pola))
    if not files:
        print(f"   [!] tidak ada {pola} - kotak {kt} dilewati")
        continue
    prof = []
    for f in files:
        ds = k19.buka(f)[["thetao", "so"]]
        prof.append(k19.rata_kotak(ds, isi["batas"]).load())
    p = xr.concat(prof, "time").sortby("time")
    _, idx = np.unique(p.time.values, return_index=True)
    p = p.isel(time=np.sort(idx))
    print(f"   {kt}: {p.sizes['time']} bulan, {p.sizes['depth']} lapisan")
    for kode, pilih in [("semua", None), ("JJA", c["musim"]["JJA"]["bulan"]),
                        ("DJF", c["musim"]["DJF"]["bulan"])]:
        q = p if pilih is None else p.sel(time=p["time.month"].isin(pilih))
        m = q.mean("time")
        sd = q.std("time")
        for iz, z in enumerate(m.depth.values):
            baris.append(dict(kotak=kt, musim=kode, depth=float(z),
                              theta=float(m.thetao[iz]), sal=float(m.so[iz]),
                              theta_std=float(sd.thetao[iz]), sal_std=float(sd.so[iz])))
prof = pd.DataFrame(baris).dropna(subset=["theta", "sal"])
if prof.empty:
    sys.exit("Tidak ada data GLORYS. Jalankan 01_unduh_glorys_bulanan.py dulu.")
# densitas potensial sigma0 (TEOS-10)
for kt, isi in c["kotak_ts"].items():
    m = prof.kotak == kt
    x0, x1, y0, y1 = isi["batas"]
    SA = gsw.SA_from_SP(prof.loc[m, "sal"], prof.loc[m, "depth"], (x0 + x1) / 2, (y0 + y1) / 2)
    CT = gsw.CT_from_pt(SA, prof.loc[m, "theta"])
    prof.loc[m, "sigma0"] = gsw.sigma0(SA, CT)
prof.to_csv(f_prof, index=False, float_format="%.4f")
print(f"   simpan {f_prof.name}")

# ---------------- 3. Argo (+ WOD) ----------------
bag = []
for f in sorted((k19.RAW / "argo").glob("argo_*.csv")):
    d = pd.read_csv(f)
    if len(d):
        bag.append(d.rename(columns={"LONGITUDE": "lon", "LATITUDE": "lat", "TIME": "time",
                                     "PRES": "depth", "TEMP": "temp", "PSAL": "sal"}))
for f in sorted((k19.RAW / "wod").glob("*.csv")):
    d = pd.read_csv(f)
    if {"lon", "lat", "time", "depth", "temp", "sal"} <= set(d.columns):
        bag.append(d.assign(sumber="WOD"))
argo = pd.concat(bag, ignore_index=True) if bag else pd.DataFrame()
if len(argo):
    argo = argo.dropna(subset=["temp", "sal", "depth"])
    argo["kotak"] = ""
    for kt, isi in c["kotak_ts"].items():
        x0, x1, y0, y1 = isi["batas"]
        m = argo.lon.between(x0, x1) & argo.lat.between(y0, y1)
        argo.loc[m, "kotak"] = kt
    argo = argo[argo.kotak != ""].copy()
    SA = gsw.SA_from_SP(argo.sal, argo.depth, argo.lon, argo.lat)
    argo["theta"] = gsw.pt0_from_t(SA, argo.temp, argo.depth)
    argo.to_csv(D / "argo_profil_kotak.csv", index=False, float_format="%.4f")
    print("   titik Argo/WOD per kotak:", argo.kotak.value_counts().to_dict())
else:
    print("   (tidak ada data Argo/WOD - diagram hanya dari GLORYS)")

# Profil rata-rata Argo per kotak (bin kedalaman 25 m, minimal 10 titik per bin)
prof_argo = pd.DataFrame()
if len(argo):
    bins = np.arange(0, 2025, 25)
    a2 = argo.copy()
    a2["bin"] = pd.cut(a2.depth, bins, labels=0.5 * (bins[1:] + bins[:-1]))
    g = a2.groupby(["kotak", "bin"], observed=True).agg(sal=("sal", "mean"), theta=("theta", "mean"),
                                                         n=("sal", "size")).reset_index()
    g = g[g.n >= 10].rename(columns={"bin": "depth"})
    g["depth"] = g.depth.astype(float)
    g["musim"] = "semua"
    prof_argo = g
    n_prof = argo.groupby(["kotak", "lon", "lat", "time"]).ngroups
    prof_argo.to_csv(D / "profil_rerata_argo.csv", index=False, float_format="%.4f")
    print(f"   profil rata-rata Argo (bin 25 m) disimpan; {n_prof} profil total")

# ---------------- 4. ekstrem salinitas ----------------
eks = []
sumber_prof = [("GLORYS", prof)]
if len(prof_argo):
    sumber_prof.append(("Argo", prof_argo.assign(sigma0=np.nan)))
for sumber, (kt, kode), g in [(sb, k, g) for sb, pf in sumber_prof
                              for k, g in pf.groupby(["kotak", "musim"])]:
    for nama, (z0, z1), fn in [("S_maks", c["kz"]["jendela_smaks"], np.argmax),
                               ("S_min", c["kz"]["jendela_smin"], np.argmin)]:
        w = g[(g.depth >= z0) & (g.depth <= z1)]
        if len(w) < 3:
            continue
        i = fn(w.sal.values)
        eks.append(dict(sumber=sumber, kotak=kt, musim=kode, ekstrem=nama, salinitas=round(w.sal.iloc[i], 4),
                        kedalaman_m=round(w.depth.iloc[i], 1), theta_C=round(w.theta.iloc[i], 3),
                        sigma0=round(w.sigma0.iloc[i], 3)))
eks = pd.DataFrame(eks)
eks.to_csv(D / "ekstrem_salinitas.csv", index=False)
print(eks[eks.musim == "semua"].to_string(index=False))
if len(prof_argo):
    print("\n   Pembanding S-maks GLORYS vs Argo (rata-rata 2005-2024):")
    e = eks[(eks.musim == "semua") & (eks.ekstrem == "S_maks")]
    print(e.pivot(index="kotak", columns="sumber", values="salinitas").to_string())

# ---------------- Gambar 04: diagram T-S ----------------
s_rng = np.linspace(prof.sal.min() - 0.2, prof.sal.max() + 0.2, 120)
t_rng = np.linspace(min(prof.theta.min(), 2) - 0.5, prof.theta.max() + 1, 120)
SS, TT = np.meshgrid(s_rng, t_rng)
SA_ = gsw.SA_from_SP(SS, 0, 125, -8)
SG = gsw.sigma0(SA_, gsw.CT_from_pt(SA_, TT))
fig, axs = plt.subplots(1, 3, figsize=(20, 7), sharey=True)
for ax, kode in zip(axs, ["semua", "JJA", "DJF"]):
    cs = ax.contour(SS, TT, SG, levels=np.arange(20, 28.5, 0.5), colors="0.7", linewidths=0.6)
    ax.clabel(cs, fmt="%.1f", fontsize=7)
    if len(argo):
        for kt in WARNA:
            a_ = argo[argo.kotak == kt]
            if kode != "semua":
                a_ = a_[pd.to_datetime(a_.time).dt.month.isin(c["musim"][kode]["bulan"])]
            ax.scatter(a_.sal, a_.theta, s=4, color=WARNA[kt], alpha=0.35, lw=0)
    for kt, isi in c["kotak_ts"].items():
        g = prof[(prof.kotak == kt) & (prof.musim == kode)]
        if g.empty:
            continue
        ax.plot(g.sal, g.theta, "-", color=WARNA[kt], lw=2.5, label=isi["label"])
        for zt in [100, 300, 500, 1000]:
            j = (g.depth - zt).abs().idxmin()
            ax.plot(g.sal[j], g.theta[j], "o", color=WARNA[kt], mec="k", ms=6)
            if kt == "sawu":
                ax.annotate(f"{zt} m", (g.sal[j], g.theta[j]), fontsize=7, xytext=(4, -8),
                            textcoords="offset points")
    ax.set_xlabel("Salinitas (psu)")
    ax.set_title(f"Diagram T-S - {kode}")
    ax.grid(alpha=0.3)
axs[0].set_ylabel("Suhu potensial θ (°C)")
axs[0].legend(fontsize=8, loc="lower right")
fig.suptitle("Garis = profil rata-rata GLORYS per kotak; titik kecil = Argo; kontur = σ₀ (kg m⁻³)")
k19.simpan_fig(fig, F / "04_diagram_TS_hulu_hilir.png",
               "CMEMS GLORYS12 bulanan, Argo (argopy); olahan Kelompok 19")

# ---------------- Gambar 05: profil S(z) dan θ(z) ----------------
fig, axs = plt.subplots(1, 2, figsize=(12, 7), sharey=True)
for kt, isi in c["kotak_ts"].items():
    g = prof[(prof.kotak == kt) & (prof.musim == "semua")]
    if g.empty:
        continue
    axs[0].plot(g.sal, g.depth, color=WARNA[kt], lw=2, label=isi["label"])
    axs[0].fill_betweenx(g.depth, g.sal - g.sal_std, g.sal + g.sal_std, color=WARNA[kt], alpha=0.15)
    axs[1].plot(g.theta, g.depth, color=WARNA[kt], lw=2)
for (z0, z1), w in [(c["kz"]["jendela_smaks"], "0.85"), (c["kz"]["jendela_smin"], "0.93")]:
    for ax in axs:
        ax.axhspan(z0, z1, color=w, zorder=0)
axs[0].invert_yaxis()
axs[0].set_ylim(1500, 0)
axs[0].set_ylabel("Kedalaman (m)")
axs[0].set_xlabel("Salinitas (psu)")
axs[1].set_xlabel("θ (°C)")
axs[0].legend(fontsize=8)
for ax in axs:
    ax.grid(alpha=0.3)
fig.suptitle("Profil rata-rata 2005-2024 (arsir = ±1 simpangan baku bulanan; "
             "pita abu = jendela pencarian S-maks/S-min)")
k19.simpan_fig(fig, F / "05_profil_salinitas_suhu.png", "CMEMS GLORYS12 bulanan; olahan Kelompok 19")
print("\nSelesai NADILA 05.")
