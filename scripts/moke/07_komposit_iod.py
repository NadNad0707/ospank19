"""
MOKE 07 - Komposit anomali SST & klorofil menurut fase IOD (IOD+, IOD-, netral).

Cara: untuk tiap musim (JJA, SON) dan tiap kelas tahun (dari iod_years.csv),
rata-ratakan peta anomali. Uji beda IOD+ vs netral dan IOD- vs netral pada
rata-rata kotak memakai uji-t Welch (sampel = tahun, bukan bulan, supaya
tidak terlalu optimistis). Juga korelasi anomali kotak (SON) dengan DMI (SON).

Catatan: beberapa tahun IOD bersamaan dengan El Nino/La Nina (kolom kelas_enso).
Sebutkan ini sebagai keterbatasan: efek IOD dan ENSO tidak bisa dipisahkan
sepenuhnya dengan komposit sederhana.

Hasil: data/derived/moke/komposit_iod_sst.nc, komposit_iod_chl.nc, tabel_komposit_iod_kotak.csv,
       korelasi_dmi_kotak.csv ; figures/moke/06-07
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import xarray as xr  # noqa: E402
from scipy import stats  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import k19  # noqa: E402

c = k19.cfg()
D = k19.DERIVED / "moke"
F = k19.FIG / "moke"
k19.judul("MOKE 07 - Komposit IOD")
if not (D / "iod_years.csv").exists():
    sys.exit("iod_years.csv belum ada. Jalankan 04_unduh_indeks_iklim.py dulu.")
iod = pd.read_csv(D / "iod_years.csv").set_index("tahun")
a_sst = xr.open_dataset(D / "ostia_anomali.nc")["sst_anom"].load()
a_chl = xr.open_dataset(D / "klorofil_anomali.nc")["log10chl_anom"].load()
print("Tahun per kelas:")
for k in ["IOD+", "IOD-", "netral"]:
    th = iod.index[iod.kelas_iod == k].tolist()
    print(f"   {k}: {th}")


def rata_musim_per_tahun(da, bulan):
    """Rata-rata anomali bulan-bulan musim itu untuk tiap tahun -> dim 'tahun'."""
    sub = da.sel(time=da["time.month"].isin(bulan))
    return sub.groupby("time.year").mean().rename(year="tahun")


hasil, tabel, kor = {}, [], []
for kode in ["JJA", "SON"]:
    bulan = c["musim"][kode]["bulan"]
    for nama, da in [("sst", a_sst), ("chl", a_chl)]:
        th_da = rata_musim_per_tahun(da, bulan)
        kelas = iod.reindex(th_da.tahun.values).kelas_iod.values
        for k in ["IOD+", "IOD-", "netral"]:
            pilih = th_da.sel(tahun=th_da.tahun[kelas == k])
            hasil[f"{nama}_{kode}_{k.replace('+', 'pos').replace('-', 'neg')}"] = pilih.mean("tahun")
        # per kotak
        for kt, isi in c["kotak"].items():
            s = k19.rata_kotak(th_da, isi["batas"]).to_series()
            grup = {k: s[kelas == k].dropna() for k in ["IOD+", "IOD-", "netral"]}
            p_pos = stats.ttest_ind(grup["IOD+"], grup["netral"], equal_var=False).pvalue \
                if len(grup["IOD+"]) > 1 and len(grup["netral"]) > 1 else np.nan
            p_neg = stats.ttest_ind(grup["IOD-"], grup["netral"], equal_var=False).pvalue \
                if len(grup["IOD-"]) > 1 and len(grup["netral"]) > 1 else np.nan
            tabel.append(dict(musim=kode, variabel=nama, kotak=kt, label=isi["label"],
                              anom_IODpos=round(grup["IOD+"].mean(), 3),
                              n_IODpos=len(grup["IOD+"]),
                              anom_IODneg=round(grup["IOD-"].mean(), 3),
                              n_IODneg=len(grup["IOD-"]),
                              anom_netral=round(grup["netral"].mean(), 3),
                              n_netral=len(grup["netral"]),
                              p_IODpos_vs_netral=round(p_pos, 3),
                              p_IODneg_vs_netral=round(p_neg, 3)))
            if kode == "SON":
                dmi = iod.reindex(s.index).dmi_son
                ok = s.notna() & dmi.notna()
                r, p = stats.pearsonr(dmi[ok], s[ok]) if ok.sum() > 3 else (np.nan, np.nan)
                kor.append(dict(variabel=nama, kotak=kt, label=isi["label"],
                                r_dengan_DMI_SON=round(r, 3), p=round(p, 3), n_tahun=int(ok.sum())))

# SST (grid 0,05°) dan klorofil (grid 4 km) disimpan TERPISAH: kalau digabung dalam satu
# Dataset, xarray menyatukan kedua grid sehingga muncul garis-garis NaN di peta.
ds = {}
for nama, sat in [("sst", "degC"), ("chl", "anomali log10(mg m-3)")]:
    d = xr.Dataset({k: v for k, v in hasil.items() if k.startswith(nama + "_")})
    d.attrs["keterangan"] = f"Komposit anomali musiman per kelas IOD ({nama}, {sat}). Script moke/07."
    d.to_netcdf(D / f"komposit_iod_{nama}.nc")
    ds.update({k: d[k] for k in d.data_vars})
tab = pd.DataFrame(tabel)
tab.to_csv(D / "tabel_komposit_iod_kotak.csv", index=False)
pd.DataFrame(kor).to_csv(D / "korelasi_dmi_kotak.csv", index=False)
print("\nRingkasan per kotak (SON):")
print(tab[tab.musim == "SON"][["variabel", "label", "anom_IODpos", "anom_IODneg", "anom_netral",
                                "p_IODpos_vs_netral"]].to_string(index=False))
print("\nKorelasi dengan DMI SON:")
print(pd.DataFrame(kor).to_string(index=False))

# Gambar 06: peta komposit
for nama, cmap, lim, lab in [("sst", "RdBu_r", 1.0, "Anomali SST (°C)"),
                             ("chl", "BrBG", 0.3, "Anomali log10 klorofil")]:
    fig, axs = plt.subplots(2, 3, figsize=(20, 8))
    for i, kode in enumerate(["JJA", "SON"]):
        pos = ds[f"{nama}_{kode}_IODpos"]
        neg = ds[f"{nama}_{kode}_IODneg"]
        for j, (da, t) in enumerate([(pos, "IOD+"), (neg, "IOD-"), (pos - neg, "IOD+ dikurangi IOD-")]):
            k19.peta(axs[i, j], da, f"{c['musim'][kode]['label']} - {t}", cmap=cmap,
                     vmin=-lim, vmax=lim, label=lab, kotak=c["kotak"])
    fig.suptitle(f"Komposit anomali {nama.upper()} menurut fase IOD (2005-2024)", fontsize=13)
    k19.simpan_fig(fig, F / f"06_komposit_iod_{nama}.png",
                   "CMEMS OSTIA/Ocean Colour, NOAA PSL DMI; olahan K19")

# Gambar 07: batang per kotak (SON)
fig, axs = plt.subplots(1, 2, figsize=(15, 4.8))
for ax, nama, yl in [(axs[0], "sst", "Anomali SST (°C)"), (axs[1], "chl", "Anomali log10 klorofil")]:
    t = tab[(tab.musim == "SON") & (tab.variabel == nama)]
    x = np.arange(len(t))
    for dx, kol, w, lab in [(-0.27, "anom_IODpos", "tab:red", "IOD+"),
                            (0, "anom_netral", "0.6", "netral"),
                            (0.27, "anom_IODneg", "tab:blue", "IOD-")]:
        ax.bar(x + dx, t[kol], 0.27, color=w, label=lab)
    ax.set_xticks(x, t.label, rotation=30, ha="right")
    ax.axhline(0, color="k", lw=0.6)
    ax.set_ylabel(yl)
    ax.set_title(f"Anomali SON per kotak ({nama.upper()})")
    ax.grid(axis="y", alpha=0.3)
axs[0].legend()
k19.simpan_fig(fig, F / "07_komposit_iod_per_kotak.png", "CMEMS, NOAA PSL DMI; olahan K19")
print("\nSelesai MOKE 07.")
