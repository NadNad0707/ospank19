"""
MOKE 08 - Bahan B4: memisahkan pendinginan akibat mixing pasut (selat) dari
upwelling musiman (pantai selatan).

Gagasan fisis:
  - Mixing pasut sebanding dengan U^3 (kuat saat purnama, lemah saat perbani).
    Jadi jika pendinginan di selat dikendalikan mixing pasut, SST di selat
    seharusnya berosilasi dengan periode ~14,77 hari (siklus MSf) dan paling
    dingin sedikit setelah pasang purnama.
  - Upwelling Ekman dikendalikan angin musiman -> sinyal musiman, bukan 14,8 hari.

Langkah:
  1. MUR (0,01 derajat): hitung rata-rata harian tiap kotak + peta bulanan
     (dikerjakan per file bulanan agar hemat memori).
  2. High-pass: SST dikurangi rata-rata bergerak 31 hari (buang musim & IOD).
  3. Spektrum Welch: cari puncak di 1/14,77 siklus/hari. Rasio puncak =
     rapat daya pita 13,5-16 hari dibagi rapat daya pita tetangga.
  4. Komposit fase purnama-perbani: regresi SST high-pass terhadap
     cos & sin fase MSf -> amplitudo (C) dan keterlambatan (hari setelah
     bulan baru/purnama). Dihitung untuk semua bulan, JJA, dan DJF.
     p-value memakai derajat kebebasan efektif (1 per 7 hari) karena data
     harian saling berkorelasi.
  5. Peta gradien SST musiman dari MUR (C/km) untuk melihat front di selat.
Semua juga dihitung dengan OSTIA (2005-2024) sebagai pembanding.

Hasil: data/derived/moke/harian_kotak_mur.csv, mur_musiman.nc,
       tabel_purnama_perbani.csv ; figures/moke/08-10
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import xarray as xr  # noqa: E402
from scipy import signal, stats  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import k19  # noqa: E402

c = k19.cfg()
D = k19.DERIVED / "moke"
F = k19.FIG / "moke"
k19.pastikan(k19.ANTARA)
T_MSF = 14.765  # hari
gaya = {"selat": "--", "pantai": "-", "terbuka": ":"}

# ---------------- 1. MUR per file bulanan ----------------
k19.judul("MOKE 08 - Analisis selat & siklus purnama-perbani")
files = sorted((k19.RAW / "mur").glob("mur_*.nc"))
f_hr = D / "harian_kotak_mur.csv"
f_musim = D / "mur_musiman.nc"
if files and (not f_hr.exists() or not f_musim.exists()):
    print(f"Memproses {len(files)} file MUR ...")
    harian, bulanan = [], []
    for i, f in enumerate(files, 1):
        ds = k19.buka(f)
        da = ds["analysed_sst"]
        if "altitude" in da.dims:
            da = da.isel(altitude=0, drop=True)
        da = k19.ke_celsius(da.load())
        da = da.where((da > 15) & (da < 35))
        df = pd.DataFrame({k: k19.rata_kotak(da, v["batas"]).values for k, v in c["kotak"].items()},
                          index=pd.to_datetime(da.time.values).normalize())
        harian.append(df)
        bulanan.append(da.mean("time").expand_dims(time=[pd.Timestamp(da.time.values[0]).replace(day=1)]))
        if i % 12 == 0:
            print(f"   {i}/{len(files)}", flush=True)
    hr = pd.concat(harian).sort_index()
    hr = hr[~hr.index.duplicated()]
    hr.index.name = "tanggal"
    hr.to_csv(f_hr, float_format="%.4f")
    mb = xr.concat(bulanan, "time").rename("sst")
    mb.to_dataset().to_netcdf(k19.ANTARA / "mur_bulanan.nc",
                              encoding={"sst": {"zlib": True, "dtype": "float32"}})
    musim = mb.groupby(xr.DataArray(k19.bulan_ke_musim(mb["time.month"].values, c), dims="time",
                                    coords={"time": mb.time}, name="musim")).mean()
    # gradien SST (C/km): turunan per derajat dibagi km per derajat
    km_per_deg = 6371.0 * np.pi / 180
    gy = musim.differentiate("lat") / km_per_deg
    gx = musim.differentiate("lon") / (km_per_deg * np.cos(np.deg2rad(musim.lat)))
    grad = np.sqrt(gx ** 2 + gy ** 2).rename("grad_sst")
    grad.attrs["units"] = "degC/km"
    out = xr.Dataset({"sst_musim": musim, "grad_sst_musim": grad})
    out.to_netcdf(f_musim, encoding={v: {"zlib": True, "dtype": "float32"} for v in out.data_vars})
    print("   simpan harian_kotak_mur.csv, mur_musiman.nc")
elif not files:
    print("   [!] Tidak ada file MUR - analisis hanya memakai OSTIA.")

# ---------------- 2-4. spektrum & komposit ----------------
sumber = {"OSTIA": D / "harian_kotak_ostia.csv"}
if f_hr.exists():
    sumber["MUR"] = f_hr


def high_pass(s: pd.Series) -> pd.Series:
    s = s.asfreq("D").interpolate(limit=5, limit_area="inside")
    return s - s.rolling(31, center=True, min_periods=25).mean()


def regresi_msf(s: pd.Series):
    s = s.dropna()
    if len(s) < 120:
        return [np.nan] * 4
    ph = 2 * np.pi * k19.fase_purnama_perbani(s.index)
    X = np.column_stack([np.ones(len(s)), np.cos(ph), np.sin(ph)])
    b, *_ = np.linalg.lstsq(X, s.values, rcond=None)
    amp = np.hypot(b[1], b[2])
    # fase minimum (paling dingin): cos(ph - ph0) dengan amplitudo positif
    ph_maks = np.arctan2(b[2], b[1])
    ph_min = np.mod(ph_maks + np.pi, 2 * np.pi)
    # hari relatif terhadap bulan baru/purnama, dalam rentang -7,4..+7,4 (negatif = sebelum)
    hari_dingin = (np.mod(ph_min / (2 * np.pi) + 0.5, 1.0) - 0.5) * T_MSF
    resid = s.values - X @ b
    r2 = 1 - np.sum(resid ** 2) / np.sum((s.values - s.values.mean()) ** 2)
    n_eff = max(len(s) / 7.0, 6)                     # ~1 data bebas per 7 hari
    F_ = (r2 / 2) / ((1 - r2) / (n_eff - 3))
    p = 1 - stats.f.cdf(F_, 2, n_eff - 3)
    return amp, hari_dingin, p, len(s)


baris = []
spek = {}
komp = {}
for nm, path in sumber.items():
    df = pd.read_csv(path, index_col=0, parse_dates=True)
    for k, isi in c["kotak"].items():
        hp = high_pass(df[k])
        x = hp.dropna()
        if len(x) < 365:
            continue
        f, P = signal.welch(x.values, fs=1.0, nperseg=min(512, len(x) // 4), detrend="linear")
        spek[(nm, k)] = (f, P)
        pita = (f >= 1 / 16) & (f <= 1 / 13.5)
        tetangga = ((f >= 1 / 25) & (f < 1 / 18)) | ((f > 1 / 12) & (f <= 1 / 9))
        rasio = P[pita].mean() / P[tetangga].mean()
        fase = k19.fase_purnama_perbani(hp.index)
        bins = np.linspace(0, 1, 17)
        g = pd.Series(hp.values, index=pd.cut(fase, bins, include_lowest=True)).groupby(level=0, observed=False)
        komp[(nm, k)] = (0.5 * (bins[1:] + bins[:-1]) * T_MSF, g.mean().values,
                         (g.std() / np.sqrt(g.count() / 7)).values)
        for label_musim, bulan in [("semua", list(range(1, 13))),
                                   ("JJA", c["musim"]["JJA"]["bulan"]),
                                   ("DJF", c["musim"]["DJF"]["bulan"])]:
            sub = hp[hp.index.month.isin(bulan)]
            amp, hd, p, n = regresi_msf(sub)
            baris.append(dict(sumber=nm, kotak=k, label=isi["label"], jenis=isi["jenis"],
                              musim=label_musim, amplitudo_MSf_C=round(amp, 4),
                              hari_terdingin_relatif_purnama=round(hd, 1),
                              p_value=round(p, 4), n_hari=n,
                              rasio_puncak_spektrum_14_8hari=round(rasio, 2) if label_musim == "semua" else np.nan,
                              std_highpass_C=round(sub.std(), 4)))
tab = pd.DataFrame(baris)
tab.to_csv(D / "tabel_purnama_perbani.csv", index=False)
print(tab[tab.musim == "semua"][["sumber", "label", "amplitudo_MSf_C",
                                 "hari_terdingin_relatif_purnama", "p_value",
                                 "rasio_puncak_spektrum_14_8hari"]].to_string(index=False))

SUMBER_FIG = ("CMEMS OSTIA, NASA JPL MUR; olahan K19" if "MUR" in sumber
              else "CMEMS OSTIA (MUR tidak tersedia); olahan K19")

# Gambar 08: spektrum
srcs = list(sumber)
fig, axs = plt.subplots(1, len(srcs), figsize=(7.5 * len(srcs), 5), squeeze=False)
for ax, nm in zip(axs[0], srcs):
    for k, isi in c["kotak"].items():
        if (nm, k) in spek:
            f, P = spek[(nm, k)]
            m = f > 0
            ax.loglog(1 / f[m], P[m], gaya[isi["jenis"]], label=isi["label"])
    ax.axvline(T_MSF, color="r", lw=1)
    ax.text(T_MSF * 1.03, ax.get_ylim()[1] * 0.5, "14,77 hari (MSf)", color="r", fontsize=8)
    ax.invert_xaxis()
    ax.set_xlim(60, 2)
    ax.set_xlabel("Periode (hari)")
    ax.set_ylabel("Rapat daya (°C² per siklus/hari)")
    ax.set_title(f"Spektrum SST high-pass ({nm})")
    ax.grid(alpha=0.3, which="both")
axs[0, 0].legend(fontsize=7)
k19.simpan_fig(fig, F / "08_spektrum_sst_kotak.png", SUMBER_FIG)

# Gambar 09: komposit fase purnama-perbani
fig, axs = plt.subplots(1, len(srcs), figsize=(7.5 * len(srcs), 4.8), squeeze=False)
for ax, nm in zip(axs[0], srcs):
    for k, isi in c["kotak"].items():
        if (nm, k) in komp:
            x, m, e = komp[(nm, k)]
            ax.errorbar(x, m, yerr=e, fmt=gaya[isi["jenis"]] + "o", ms=3, capsize=2, label=isi["label"])
    ax.axvline(0, color="k", lw=0.5)
    ax.axvline(T_MSF / 2, color="0.5", lw=0.5, ls="--")
    ax.text(0.2, ax.get_ylim()[0], "bulan baru/purnama", fontsize=7)
    ax.text(T_MSF / 2 + 0.2, ax.get_ylim()[0], "perbani", fontsize=7)
    ax.axhline(0, color="k", lw=0.5)
    ax.set_xlabel("Hari setelah bulan baru/purnama")
    ax.set_ylabel("Anomali SST high-pass (°C)")
    ax.set_title(f"Komposit siklus purnama-perbani ({nm})")
    ax.grid(alpha=0.3)
axs[0, 0].legend(fontsize=7)
k19.simpan_fig(fig, F / "09_komposit_purnama_perbani.png", SUMBER_FIG)

# Gambar 10: front (gradien SST) musiman MUR
if f_musim.exists():
    ms = xr.open_dataset(f_musim)
    fig, axs = plt.subplots(2, 4, figsize=(20, 7.5))
    for i, m in enumerate(["DJF", "MAM", "JJA", "SON"]):
        k19.peta(axs[0, i], ms.sst_musim.sel(musim=m), c["musim"][m]["label"] + " - SST MUR",
                 label="°C", kotak=c["kotak"])
        k19.peta(axs[1, i], ms.grad_sst_musim.sel(musim=m), "Gradien SST (front)",
                 cmap="inferno_r", vmin=0, vmax=float(ms.grad_sst_musim.quantile(0.98)),
                 label="°C/km", kotak=c["kotak"])
    k19.simpan_fig(fig, F / "10_mur_sst_dan_front_musiman.png", "NASA JPL MUR v4.1 (ERDDAP); olahan K19")
print("\nSelesai MOKE 08.")
