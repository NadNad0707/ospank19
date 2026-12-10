"""
NADILA 04 - Transpor Arlindo pada penampang Selat Ombai dari GLORYS harian.

Rumus:  T(t) = - SUM_z SUM_y  u(t,z,y) * dz * dy          [m^3/s], 1 Sv = 10^6 m^3/s
  u  = kecepatan zonal (timur positif) dari GLORYS (uo)
  tanda minus -> transpor ke BARAT (keluar dari Laut Banda menuju Laut Sawu) POSITIF
  dy = jarak antartitik lintang = R * (pi/180) * dlat   (R = 6.371.000 m)
  dz = tebal lapisan model: batas lapisan = titik tengah antar-kedalaman pusat sel
Penampang = garis bujur tetap (config.yaml -> ombai.bujur), titik laut yang
bersambung di antara Alor dan Timor dipilih otomatis dari masker data.

Keterbatasan: sel dasar sebagian (partial cell) tidak dihitung persis;
resolusi 1/12 derajat (~9 km) hanya beberapa titik melintang selat.

Hasil (data/derived/nadila/):
  transpor_ombai_harian.csv, transpor_ombai_bulanan.csv, transpor_ombai_statistik.csv,
  transpor_ombai_klimatologi.csv, penampang_ombai_musiman.nc, (transpor_iod.csv)
Gambar: figures/nadila/00-03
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
o = c["ombai"]
D = k19.DERIVED / "nadila"
F = k19.FIG / "nadila"
k19.pastikan(D, F)
NB = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
SUMBER = "CMEMS GLORYS12 (GLOBAL_MULTIYEAR_PHY_001_030) harian; olahan Kelompok 19"

k19.judul("NADILA 04 - Transpor Arlindo Selat Ombai")
ds = k19.gabung_tahunan(k19.RAW / "glorys_ombai", "ombai_*.nc")
ds = ds.sel(lon=o["bujur"], method="nearest")
bujur_dipakai = float(ds.lon)
print(f"   bujur penampang dipakai: {bujur_dipakai:.3f} BT, {ds.sizes['time']} hari")
ds = ds.load()

# --- pilih titik laut bersambung yang memuat lintang_acuan ---
laut = ds.uo.isel(depth=0).notnull().any("time").values
lat = ds.lat.values
i0 = int(np.abs(lat - o["lintang_acuan"]).argmin())
if not laut[i0]:
    sys.exit("lintang_acuan di config.yaml jatuh di daratan model. Ubah nilainya.")
a = i0
while a - 1 >= 0 and laut[a - 1]:
    a -= 1
b = i0
while b + 1 < len(lat) and laut[b + 1]:
    b += 1
tertutup = (a > 0) and (b < len(lat) - 1)
print(f"   titik laut penampang: {lat[a]:.3f} s/d {lat[b]:.3f} (n={b - a + 1})")
if not tertutup:
    print("   [!] PERINGATAN: penampang tidak diapit daratan di kedua ujung. Perlebar "
          "lintang_min/lintang_maks di config.yaml lalu unduh ulang (script 02).")
sec = ds.isel(lat=slice(a, b + 1))

# --- tebal lapisan dz dan lebar dy ---
z = sec.depth.values
batas = np.concatenate([[0.0], 0.5 * (z[1:] + z[:-1]), [z[-1] + 0.5 * (z[-1] - z[-2])]])
dz = xr.DataArray(np.diff(batas), dims="depth", coords={"depth": z})
dlat = float(np.abs(np.diff(ds.lat.values)).mean())
dy = 6371000.0 * np.pi / 180 * dlat
luas = (sec.uo.notnull() * dz * dy)                       # m^2 per sel
fluks = (-sec.uo.fillna(0) * dz * dy)                     # m^3/s per sel, barat positif

hasil = pd.DataFrame(index=pd.to_datetime(sec.time.values))
hasil["total_Sv"] = fluks.sum(("depth", "lat")).values / 1e6
for z0, z1 in o["lapisan"]:
    m = (sec.depth >= z0) & (sec.depth < z1)
    hasil[f"lapisan_{z0}_{z1}m_Sv"] = fluks.where(m).sum(("depth", "lat")).values / 1e6
hasil.index.name = "tanggal"
hasil.to_csv(D / "transpor_ombai_harian.csv", float_format="%.4f")
bul = hasil.resample("MS").mean()
bul.to_csv(D / "transpor_ombai_bulanan.csv", float_format="%.4f")
klim = bul.groupby(bul.index.month).agg(["mean", "std"])
klim.columns = [f"{a_}_{b_}" for a_, b_ in klim.columns]
klim.index.name = "bulan"
klim.to_csv(D / "transpor_ombai_klimatologi.csv", float_format="%.4f")

# --- statistik + kecepatan rata-rata tiap lapisan (dipakai untuk Kz) ---
rata_luas = luas.mean("time")
stat = []
for kol in hasil.columns:
    if kol == "total_Sv":
        A = float(rata_luas.sum())
    else:
        z0, z1 = [float(v.replace("m", "")) for v in kol.split("_")[1:3]]
        A = float(rata_luas.where((sec.depth >= z0) & (sec.depth < z1)).sum())
    s = hasil[kol]
    stat.append(dict(besaran=kol, rata2_Sv=round(s.mean(), 3), std_harian_Sv=round(s.std(), 3),
                     min_Sv=round(s.min(), 3), maks_Sv=round(s.max(), 3),
                     luas_penampang_m2=round(A), kecepatan_rata2_m_per_s=round(abs(s.mean()) * 1e6 / A, 4)
                     if A > 0 else np.nan))
stat.append(dict(besaran="info", rata2_Sv=np.nan,
                 std_harian_Sv=np.nan, min_Sv=np.nan, maks_Sv=np.nan,
                 luas_penampang_m2=np.nan, kecepatan_rata2_m_per_s=np.nan))
st = pd.DataFrame(stat)
st.loc[st.besaran == "info", "besaran"] = (f"bujur={bujur_dipakai:.3f}; lintang {lat[a]:.3f}..{lat[b]:.3f}; "
                                           f"tanda: positif = ke barat (keluar Banda)")
st.to_csv(D / "transpor_ombai_statistik.csv", index=False)
print(st.to_string(index=False))

# --- penampang rata-rata musiman (u, T, S) ---
musim = xr.DataArray(k19.bulan_ke_musim(sec["time.month"].values, c), dims="time",
                     coords={"time": sec.time}, name="musim")
pm = sec[["uo", "thetao", "so"]].groupby(musim).mean()
pm = xr.concat([pm, sec[["uo", "thetao", "so"]].mean("time").expand_dims(musim=["semua"])], dim="musim")
pm.attrs["keterangan"] = f"Penampang Ombai pada bujur {bujur_dipakai:.3f}; uo timur positif (m/s)"
pm.to_netcdf(D / "penampang_ombai_musiman.nc")

# --- IOD (jika file Moke sudah ada) ---
f_iod = k19.DERIVED / "moke" / "iod_years.csv"
if f_iod.exists():
    iod = pd.read_csv(f_iod).set_index("tahun")
    an = bul["total_Sv"] - bul["total_Sv"].groupby(bul.index.month).transform("mean")
    rows = []
    for kode in ["JJA", "SON"]:
        s = an[an.index.month.isin(c["musim"][kode]["bulan"])]
        s = s.groupby(s.index.year).mean()
        kel = iod.reindex(s.index).kelas_iod
        for k in ["IOD+", "IOD-", "netral"]:
            rows.append(dict(musim=kode, kelas=k, anomali_transpor_Sv=round(s[kel == k].mean(), 3),
                             n_tahun=int((kel == k).sum())))
    pd.DataFrame(rows).to_csv(D / "transpor_iod.csv", index=False)
    print(pd.DataFrame(rows).to_string(index=False))
else:
    print("   (iod_years.csv dari Moke belum ada - komposit IOD transpor dilewati;"
          " jalankan ulang script ini setelah Moke menjalankan 04)")

# ---------------- Gambar ----------------
# 00: cek lokasi penampang di atas peta SST permukaan GLORYS bulanan
fu = sorted((k19.RAW / "glorys").glob("glorys_utama_*.nc"))
fig, ax = plt.subplots(figsize=(8, 5))
if fu:
    g = k19.buka(fu[0])["thetao"].isel(time=0, depth=0)
    g = k19.potong_kotak(g, [123.5, 126.5, -10.0, -7.5])
    k19.peta(ax, g, "Cek lokasi penampang Ombai (garis merah)", label="SST GLORYS (°C)")
ax.plot([bujur_dipakai] * 2, [lat[a], lat[b]], "r-", lw=3)
ax.plot([bujur_dipakai] * 2, [o["lintang_min"], o["lintang_maks"]], "r:", lw=1)
ax.set_title("Cek lokasi penampang Ombai (garis merah tebal = titik laut yang dipakai)")
k19.simpan_fig(fig, F / "00_cek_penampang_ombai.png", SUMBER)

# 01: deret waktu
fig, axs = plt.subplots(2, 1, figsize=(15, 8))
axs[0].plot(hasil.index, hasil.total_Sv, color="0.7", lw=0.4, label="harian")
axs[0].plot(bul.index, bul.total_Sv, "k", lw=1.5, label="bulanan")
for kol in [k for k in bul.columns if k.startswith("lapisan")]:
    axs[0].plot(bul.index, bul[kol], lw=1, label=kol.replace("lapisan_", "").replace("_Sv", ""))
axs[0].axhline(0, color="k", lw=0.5)
axs[0].set_ylabel("Transpor (Sv), + = ke barat")
axs[0].set_title(f"Transpor Arlindo Selat Ombai (GLORYS, bujur {bujur_dipakai:.2f}°BT)")
axs[0].legend(fontsize=8, ncol=5)
axs[0].grid(alpha=0.3)
x = np.arange(1, 13)
axs[1].bar(x, klim["total_Sv_mean"], yerr=klim["total_Sv_std"], color="tab:blue", alpha=0.7,
           capsize=3, label="total")
for kol in [k for k in bul.columns if k.startswith("lapisan")]:
    axs[1].plot(x, klim[f"{kol}_mean"], "o-", label=kol.replace("lapisan_", "").replace("_Sv", ""))
axs[1].set_xticks(x, NB)
axs[1].set_ylabel("Transpor (Sv)")
axs[1].set_title("Klimatologi bulanan (galat = simpangan baku antartahun)")
axs[1].legend(fontsize=8)
axs[1].grid(alpha=0.3)
k19.simpan_fig(fig, F / "01_transpor_ombai_deret_waktu.png", SUMBER)

# 02-03: penampang u, T, S
for kode, nmf in [("semua", "02_penampang_ombai_rata2.png"), ("JJA", "03a_penampang_ombai_JJA.png"),
                  ("DJF", "03b_penampang_ombai_DJF.png")]:
    p = pm.sel(musim=kode)
    fig, axs = plt.subplots(1, 3, figsize=(18, 5), sharey=True)
    lim = float(np.nanmax(np.abs(pm.uo.values)))
    for ax, v, cm_, lab in [(axs[0], -p.uo, "RdBu_r", "kecepatan ke barat (m/s)"),
                            (axs[1], p.thetao, "RdYlBu_r", "θ (°C)"),
                            (axs[2], p.so, "viridis", "S (psu)")]:
        kw = dict(vmin=-lim, vmax=lim) if ax is axs[0] else {}
        im = ax.pcolormesh(p.lat, p.depth, v, cmap=cm_, shading="auto", **kw)
        plt.colorbar(im, ax=ax, label=lab)
        ax.set_xlabel("Lintang (°)")
        ax.set_facecolor("0.6")
    axs[0].set_ylabel("Kedalaman (m)")
    axs[0].invert_yaxis()
    axs[0].set_yscale("symlog", linthresh=200)
    fig.suptitle(f"Penampang Selat Ombai ({bujur_dipakai:.2f}°BT) - {kode} "
                 f"(kiri: positif = ke barat/keluar Banda)")
    k19.simpan_fig(fig, F / nmf, SUMBER)
print("\nSelesai NADILA 04. CEK figures/nadila/00_cek_penampang_ombai.png")
