"""
MOKE 05 - Kendali mutu (QC) + rata-rata bulanan + deret waktu harian per kotak
untuk OSTIA (SST) dan klorofil-a.

Langkah QC (dicatat di data/derived/moke/qc_laporan.csv):
  1. Satuan: SST Kelvin -> derajat C; klorofil dalam mg m^-3.
  2. Rentang wajar: SST 15-35 C, klorofil 0,01-50 mg m^-3. Di luar itu -> NaN.
  3. Celah (gap): persentase piksel laut yang kosong per tahun.
  4. Spike pada deret kotak harian: |x - median bergerak 7 hari| > K x 1,4826 x MAD
     -> ditandai & dijadikan NaN, lalu celah <= 3 hari diisi interpolasi linier.
     K diatur di config.yaml -> qc: ambang_spike_mad (bawaan 10; 0 = matikan).
     Bawaan 10 (bukan 5) karena produk L4 sudah di-QC penyedianya; ambang 5 terbukti
     membuang ~10-16% hari, termasuk puncak bloom/pendinginan yang nyata.
Rata-rata bulanan klorofil: rata-rata aritmetik (anomali nanti dihitung pada log10).

Hasil (data/derived/moke/):
  ostia_bulanan.nc, klorofil_bulanan.nc    peta bulanan 2005-2024
  harian_kotak_ostia.csv, harian_kotak_klorofil.csv
  qc_laporan.csv
  figures/moke/00_peta_lokasi_kotak.png    <- CEK posisi kotak di sini
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import xarray as xr  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import k19  # noqa: E402

c = k19.cfg()
OUT = k19.DERIVED / "moke"
k19.pastikan(OUT, k19.FIG / "moke")
RENTANG = {"ostia": (15.0, 35.0), "klorofil": (0.01, 50.0)}
NAMA_VAR = {"ostia": "sst", "klorofil": "chl"}


AMBANG_SPIKE = float((c.get("qc") or {}).get("ambang_spike_mad", 10))


def bersihkan_spike(s: pd.Series):
    if AMBANG_SPIKE <= 0:
        return s, 0
    med = s.rolling(7, center=True, min_periods=3).median()
    dev = (s - med).abs()
    mad = dev.median()
    if not np.isfinite(mad) or mad == 0:
        return s, 0
    spike = dev > AMBANG_SPIKE * 1.4826 * mad
    s2 = s.mask(spike).interpolate(limit=3, limit_area="inside")
    return s2, int(spike.sum())


def proses(produk: str):
    k19.judul(f"QC & rata-rata bulanan: {produk}")
    folder = k19.RAW / produk
    files = sorted(folder.glob(f"{produk}_*.nc"))
    if not files:
        print(f"   [!] tidak ada file di {folder} - lewati {produk}")
        return
    var_asli = c["dataset"][produk]["variabel"]
    lo, hi = RENTANG[produk]
    tahun = sorted({int(f.name.split("_")[1]) for f in files})
    bulanan, harian, qc = [], [], []
    for th in tahun:
        bag = [k19.buka(f)[[var_asli]] for f in sorted(folder.glob(f"{produk}_{th}_*.nc"))]
        ds = xr.concat(bag, dim="time").sortby("time") if len(bag) > 1 else bag[0]
        _, idx = np.unique(ds.time.values, return_index=True)
        da = ds[var_asli].isel(time=np.sort(idx)).load()
        if "depth" in da.dims:
            da = da.isel(depth=0, drop=True)
        da = k19.ke_celsius(da) if produk == "ostia" else da
        # piksel laut = pernah punya nilai minimal sekali dalam tahun itu
        laut = da.notnull().any("time")
        n_luar = int(((da < lo) | (da > hi)).sum())
        da = da.where((da >= lo) & (da <= hi))
        kosong = float((da.isnull() & laut).sum() / max(int(laut.sum()) * da.sizes["time"], 1) * 100)
        # deret harian per kotak
        df = pd.DataFrame(index=pd.to_datetime(da.time.values))
        n_spike = {}
        for nama, isi in c["kotak"].items():
            s = pd.Series(k19.rata_kotak(da, isi["batas"]).values, index=df.index)
            s, n = bersihkan_spike(s)
            df[nama] = s
            n_spike[nama] = n
        harian.append(df)
        bulanan.append(da.resample(time="MS").mean())
        qc.append(dict(produk=produk, tahun=th, ambang_spike_mad=AMBANG_SPIKE, jumlah_hari=da.sizes["time"],
                       persen_piksel_laut_kosong=round(kosong, 2),
                       nilai_di_luar_rentang=n_luar,
                       spike_total_kotak=sum(n_spike.values()),
                       **{f"spike_{k}": v for k, v in n_spike.items()}))
        print(f"   {th}: {da.sizes['time']} hari, kosong {kosong:.2f}%, "
              f"di luar rentang {n_luar}, spike {sum(n_spike.values())}", flush=True)

    vb = NAMA_VAR[produk]
    bl = xr.concat(bulanan, dim="time").rename(vb)
    bl.attrs = {"units": "degC" if produk == "ostia" else "mg m-3",
                "keterangan": "rata-rata bulanan setelah QC (script moke/05)"}
    bl.to_dataset().to_netcdf(OUT / f"{produk}_bulanan.nc",
                              encoding={vb: {"zlib": True, "complevel": 4, "dtype": "float32"}})
    hr = pd.concat(harian).sort_index()
    hr.index.name = "tanggal"
    hr.to_csv(OUT / f"harian_kotak_{produk}.csv", float_format="%.4f")
    print(f"   simpan: {produk}_bulanan.nc, harian_kotak_{produk}.csv")
    return pd.DataFrame(qc), bl


semua_qc, peta_dasar = [], {}
for produk in ["ostia", "klorofil"]:
    r = proses(produk)
    if r:
        semua_qc.append(r[0])
        peta_dasar[produk] = r[1].mean("time")
if semua_qc:
    pd.concat(semua_qc).to_csv(OUT / "qc_laporan.csv", index=False)
    print("   simpan: qc_laporan.csv")

# Peta lokasi kotak untuk pengecekan
if "ostia" in peta_dasar:
    import matplotlib.patches as mp
    fig, ax = plt.subplots(figsize=(10, 5.5))
    k19.peta(ax, peta_dasar["ostia"], "Lokasi kotak analisis di atas SST rata-rata 2005-2024",
             label="SST (°C)")
    for nama, isi in c["kotak"].items():
        x0, x1, y0, y1 = isi["batas"]
        warna = {"selat": "m", "pantai": "b", "terbuka": "k"}[isi["jenis"]]
        ax.add_patch(mp.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec=warna, lw=1.8, zorder=4))
        ax.text(x0, y1 + 0.05, isi["label"], fontsize=8, color=warna, weight="bold")
    x0, x1, y0, y1 = 119, 126, -11, -8
    ax.add_patch(mp.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec="r", ls="--", lw=1))
    ax.text(119.05, -7.85, "wilayah kajian (merah putus-putus); ungu=selat, biru=pantai, hitam=terbuka",
            fontsize=7, color="r")
    k19.simpan_fig(fig, k19.FIG / "moke" / "00_peta_lokasi_kotak.png",
                   "CMEMS OSTIA (METOFFICE-GLO-SST-L4), olahan Kelompok 19")
print("\nSelesai. CEK figures/moke/00_peta_lokasi_kotak.png: kotak tidak boleh di daratan (abu-abu).")
