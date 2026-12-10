"""
MOKE 06 - Klimatologi bulanan & musiman, anomali, dan kapan/di mana paling dingin & subur.

Definisi:
  Klimatologi bulan m = rata-rata semua bulan m 2005-2024.
  Anomali SST  = SST - klimatologi (derajat C).
  Anomali klorofil = log10(chl) - klimatologi log10(chl)  (tanpa satuan;
     +0,3 artinya ~2x lipat dari normal). Log dipakai karena sebaran klorofil
     sangat miring (lognormal).

Hasil (data/derived/moke/):
  ostia_klimatologi.nc, klorofil_klimatologi.nc   (12 bulan + 4 musim)
  ostia_anomali.nc, klorofil_anomali.nc            (anomali bulanan)
  bulanan_kotak.csv, klimatologi_kotak.csv
  tabel_puncak_musiman.csv                         (bulan terdingin/tersubur tiap kotak)
Gambar (figures/moke/): 01-05
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.colors as mcolors  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import xarray as xr  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import k19  # noqa: E402

c = k19.cfg()
D = k19.DERIVED / "moke"
F = k19.FIG / "moke"
SUMBER_SST = "CMEMS OSTIA L4 harian; olahan Kelompok 19"
SUMBER_CHL = "CMEMS Ocean Colour L4 gap-free 4 km; olahan Kelompok 19"
NAMA_BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
enc = lambda ds: {v: {"zlib": True, "complevel": 4, "dtype": "float32"} for v in ds.data_vars}  # noqa


def buka_bulanan(nama, var):
    p = D / f"{nama}_bulanan.nc"
    if not p.exists():
        sys.exit(f"{p.name} belum ada. Jalankan 05_qc_dan_bulanan.py dulu.")
    return xr.open_dataset(p)[var].load()


sst = buka_bulanan("ostia", "sst")
chl = buka_bulanan("klorofil", "chl")
lchl = np.log10(chl)

# ---------------- klimatologi grid ----------------
k19.judul("Klimatologi & anomali grid")
musim_sst = sst.groupby(xr.DataArray(k19.bulan_ke_musim(sst["time.month"].values, c),
                                     dims="time", coords={"time": sst.time}, name="musim")).mean()
musim_chl = (10 ** lchl.groupby(xr.DataArray(k19.bulan_ke_musim(chl["time.month"].values, c),
                                             dims="time", coords={"time": chl.time},
                                             name="musim")).mean())
klim_sst = sst.groupby("time.month").mean()
klim_lchl = lchl.groupby("time.month").mean()
xr.Dataset({"sst_klim_bulanan": klim_sst, "sst_klim_musim": musim_sst}).to_netcdf(
    D / "ostia_klimatologi.nc")
xr.Dataset({"chl_klim_bulanan": 10 ** klim_lchl, "chl_klim_musim": musim_chl}).to_netcdf(
    D / "klorofil_klimatologi.nc")
a_sst = (sst.groupby("time.month") - klim_sst).drop_vars("month").rename("sst_anom")
a_chl = (lchl.groupby("time.month") - klim_lchl).drop_vars("month").rename("log10chl_anom")
a_sst.attrs["units"] = "degC"
a_chl.attrs["units"] = "log10(mg m-3)"
for da, nm in [(a_sst, "ostia_anomali.nc"), (a_chl, "klorofil_anomali.nc")]:
    ds = da.to_dataset()
    ds.to_netcdf(D / nm, encoding=enc(ds))
print("   simpan klimatologi & anomali (.nc)")

# Gambar 01: peta musiman SST & klorofil
urut = ["DJF", "MAM", "JJA", "SON"]
fig, axs = plt.subplots(2, 4, figsize=(20, 7.5))
vmin, vmax = float(musim_sst.quantile(0.02)), float(musim_sst.quantile(0.98))
for i, m in enumerate(urut):
    k19.peta(axs[0, i], musim_sst.sel(musim=m), c["musim"][m]["label"], vmin=vmin, vmax=vmax,
             label="SST (°C)", kotak=c["kotak"])
    k19.peta(axs[1, i], musim_chl.sel(musim=m), "", cmap="viridis",
             norm=mcolors.LogNorm(0.05, 3), label="Klorofil-a (mg m⁻³)", kotak=c["kotak"])
fig.suptitle("Klimatologi musiman SST (atas) dan klorofil-a (bawah), 2005-2024", fontsize=13)
k19.simpan_fig(fig, F / "01_peta_musiman_sst_klorofil.png", "CMEMS OSTIA & Ocean Colour; olahan K19")

# Gambar 02: bulan terdingin & tersubur per piksel
bln_min = klim_sst.idxmin("month").where(klim_sst.isel(month=0).notnull())
bln_max = klim_lchl.idxmax("month").where(klim_lchl.isel(month=0).notnull())
amp = (klim_sst.max("month") - klim_sst.min("month"))
fig, axs = plt.subplots(1, 3, figsize=(20, 5))
cm12 = plt.get_cmap("twilight", 12)
k19.peta(axs[0], bln_min, "Bulan SST klimatologi terendah", cmap=cm12, vmin=0.5, vmax=12.5,
         label="bulan (1=Jan)", kotak=c["kotak"])
k19.peta(axs[1], bln_max, "Bulan klorofil klimatologi tertinggi", cmap=cm12, vmin=0.5, vmax=12.5,
         label="bulan (1=Jan)", kotak=c["kotak"])
k19.peta(axs[2], amp, "Amplitudo musiman SST (maks - min klimatologi)", cmap="magma_r",
         label="°C", kotak=c["kotak"])
k19.simpan_fig(fig, F / "02_peta_bulan_puncak.png", "CMEMS OSTIA & Ocean Colour; olahan K19")

# ---------------- deret per kotak ----------------
k19.judul("Deret waktu per kotak")
hs = pd.read_csv(D / "harian_kotak_ostia.csv", index_col=0, parse_dates=True)
hc = pd.read_csv(D / "harian_kotak_klorofil.csv", index_col=0, parse_dates=True)
bs = hs.resample("MS").mean()
bc = hc.resample("MS").mean()
bul = pd.concat({"sst": bs, "chl": bc}, axis=1)
bul.columns = [f"{a}_{b}" for a, b in bul.columns]
bul.index.name = "bulan"
bul.to_csv(D / "bulanan_kotak.csv", float_format="%.4f")

ks = bs.groupby(bs.index.month).mean()
kc = 10 ** np.log10(bc).groupby(bc.index.month).mean()
klim = pd.concat({"sst": ks, "chl": kc}, axis=1)
klim.columns = [f"{a}_{b}" for a, b in klim.columns]
klim.index.name = "bulan"
klim.to_csv(D / "klimatologi_kotak.csv", float_format="%.4f")

baris = []
for k, isi in c["kotak"].items():
    baris.append(dict(
        kotak=k, label=isi["label"], jenis=isi["jenis"],
        bulan_sst_min=int(ks[k].idxmin()), sst_min_C=round(ks[k].min(), 2),
        bulan_sst_maks=int(ks[k].idxmax()), sst_maks_C=round(ks[k].max(), 2),
        amplitudo_sst_C=round(ks[k].max() - ks[k].min(), 2),
        bulan_chl_maks=int(kc[k].idxmax()), chl_maks=round(kc[k].max(), 3),
        bulan_chl_min=int(kc[k].idxmin()), chl_min=round(kc[k].min(), 3),
        rasio_chl_maks_min=round(kc[k].max() / kc[k].min(), 2),
        bulan_sst_di_bawah_rata2_minus_0p5C=", ".join(
            NAMA_BULAN[m - 1] for m in ks.index if ks.loc[m, k] < ks[k].mean() - 0.5)))
tab = pd.DataFrame(baris)
tab.to_csv(D / "tabel_puncak_musiman.csv", index=False)
print(tab[["label", "bulan_sst_min", "sst_min_C", "amplitudo_sst_C",
           "bulan_chl_maks", "chl_maks", "rasio_chl_maks_min"]].to_string(index=False))

# Gambar 03: klimatologi per kotak
gaya = {"selat": "--", "pantai": "-", "terbuka": ":"}
fig, axs = plt.subplots(1, 2, figsize=(14, 4.8))
for k, isi in c["kotak"].items():
    axs[0].plot(ks.index, ks[k], gaya[isi["jenis"]], marker="o", label=isi["label"])
    axs[1].plot(kc.index, kc[k], gaya[isi["jenis"]], marker="o", label=isi["label"])
for ax, yl, t in [(axs[0], "SST (°C)", "Klimatologi SST per kotak"),
                  (axs[1], "Klorofil-a (mg m⁻³)", "Klimatologi klorofil-a per kotak")]:
    ax.set_xticks(range(1, 13), NAMA_BULAN)
    ax.axvspan(5.5, 10.5, color="0.9", zorder=0)
    ax.set_ylabel(yl)
    ax.set_title(t + " (arsir: Jun-Okt)")
    ax.grid(alpha=0.3)
axs[1].set_yscale("log")
axs[1].legend(fontsize=8, title="garis putus = selat, penuh = pantai, titik = terbuka",
              title_fontsize=7)
k19.simpan_fig(fig, F / "03_klimatologi_per_kotak.png", "CMEMS OSTIA & Ocean Colour; olahan K19")

# Gambar 04: anomali bulanan per kotak dengan arsir tahun IOD
iod_p = D / "iod_years.csv"
iod = pd.read_csv(iod_p) if iod_p.exists() else None
an_s = bs.groupby(bs.index.month).transform(lambda x: x - x.mean())
lbc = np.log10(bc)
an_c = lbc.groupby(lbc.index.month).transform(lambda x: x - x.mean())
fig, axs = plt.subplots(2, 1, figsize=(15, 8), sharex=True)
for k, isi in c["kotak"].items():
    axs[0].plot(an_s.index, an_s[k].rolling(3, center=True).mean(), gaya[isi["jenis"]],
                lw=1, label=isi["label"])
    axs[1].plot(an_c.index, an_c[k].rolling(3, center=True).mean(), gaya[isi["jenis"]],
                lw=1, label=isi["label"])
if iod is not None:
    for _, r in iod.iterrows():
        if r.kelas_iod != "netral":
            w = "tab:red" if r.kelas_iod == "IOD+" else "tab:blue"
            for ax in axs:
                ax.axvspan(pd.Timestamp(f"{r.tahun}-06-01"), pd.Timestamp(f"{r.tahun}-11-30"),
                           color=w, alpha=0.12, lw=0)
axs[0].set_ylabel("Anomali SST (°C)")
axs[1].set_ylabel("Anomali log10 klorofil")
axs[0].set_title("Anomali bulanan (rata-rata bergerak 3 bulan); arsir merah = Jun-Nov tahun IOD+, "
                 "biru = IOD-")
for ax in axs:
    ax.axhline(0, color="k", lw=0.6)
    ax.grid(alpha=0.3)
axs[0].legend(fontsize=7, ncol=3)
k19.simpan_fig(fig, F / "04_anomali_per_kotak.png", "CMEMS OSTIA & Ocean Colour, NOAA PSL DMI; olahan K19")

# Gambar 05: diagram Hovmoller klimatologi SST & klorofil sepanjang bujur (rata 10-11 LS)
pita = (-11.0, -10.0)
hov_s = k19.potong_kotak(klim_sst, [118, 127, *pita]).mean("lat")
hov_c = 10 ** k19.potong_kotak(klim_lchl, [118, 127, *pita]).mean("lat")
fig, axs = plt.subplots(1, 2, figsize=(14, 4.5))
im = axs[0].pcolormesh(hov_s.lon, hov_s.month, hov_s, cmap="RdYlBu_r", shading="auto")
plt.colorbar(im, ax=axs[0], label="SST (°C)")
im = axs[1].pcolormesh(hov_c.lon, hov_c.month, hov_c, cmap="viridis", shading="auto",
                       norm=mcolors.LogNorm(0.05, 3))
plt.colorbar(im, ax=axs[1], label="Klorofil-a (mg m⁻³)")
for ax in axs:
    ax.set_yticks(range(1, 13), NAMA_BULAN)
    ax.set_xlabel("Bujur (°BT)")
axs[0].set_title("Klimatologi SST, rata-rata lintang 10-11 °LS")
axs[1].set_title("Klimatologi klorofil-a, rata-rata lintang 10-11 °LS")
k19.simpan_fig(fig, F / "05_hovmoller_klimatologi.png", "CMEMS OSTIA & Ocean Colour; olahan K19")
print("\nSelesai MOKE 06.")
