# %% [markdown]
# # OSPAN Kelompok 19 — Bagian Azka
# ## Pasut, batimetri, dan internal tide di Selat Ombai, Laut Sawu, dan Selat Sumba
#
# **Pertanyaan bagian ini:** di mana pasut berpotensi mencampur kolom air dengan kuat?
#
# Isi notebook:
# 1. Menyiapkan data (batimetri ETOPO 2022, arus pasut HAMTIDE11a, T/S WOA23)
# 2. Peta batimetri dan penampang Selat Ombai dan Selat Sumba
# 3. Arus pasut: amplitudo M2 dan amplitudo ekuivalen dari sintesis per jam 2005–2024 (8 konstituen + koreksi nodal)
# 4. Parameter Simpson–Hunter log10(h/U³)
# 5. Kemiringan karakteristik internal tide (M2, K1) dibandingkan kemiringan dasar laut: α = s / c
# 6. Tabel lokasi penting, deret waktu bulanan 2005–2024, dan ekspor data olahan
#
# Semua jalur file relatif terhadap folder paket (`../data_mentah`, `../data_olahan`, `../gambar`, `../tabel`).

# %%
import os, subprocess, json
import numpy as np
import pandas as pd
import xarray as xr
import gsw
import pyTMD.constituents
from scipy.ndimage import gaussian_filter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
import cmocean

ROOT = os.path.abspath(os.path.join(os.getcwd(), "..")) if os.path.basename(os.getcwd()) == "notebook" else os.getcwd()
RAW, OUT, FIG, TAB = [os.path.join(ROOT, d) for d in ("data_mentah", "data_olahan", "gambar", "tabel")]
for d in (RAW, OUT, FIG, TAB):
    os.makedirs(d, exist_ok=True)

# Wilayah kajian (kartu kasus: 119–126°BT, 8–11°LS) + margin 0,5°
LON0, LON1, LAT0, LAT1 = 118.5, 126.5, -11.5, -7.5
PERIODE = ("2005-01-01", "2024-12-31")          # periode kajian kelompok
KONST = ["m2", "s2", "n2", "k2", "k1", "o1", "p1", "q1"]
OMEGA_E = 7.2921e-5                              # rad/s, rotasi Bumi
W_M2, W_K1 = 1.405189e-4, 7.292117e-5            # rad/s
plt.rcParams.update({"figure.dpi": 110, "savefig.dpi": 200, "font.size": 9})

# %% [markdown]
# ## 1. Data
# | Kode | Data | Sumber | Resolusi | Keterangan |
# |---|---|---|---|---|
# | D8 | Batimetri ETOPO 2022 v1 (15″) | NOAA NCEI, via ERDDAP CoastWatch | 15″ ≈ 460 m | dipakai sebagai pengganti GEBCO/BATNAS karena bisa diunduh langsung tanpa akun |
# | D2 | Arus pasut barotropik HAMTIDE11a (M2, S2, N2, K2, K1, O1, P1, Q1) | ICDC Universität Hamburg | 1/8° ≈ 14 km | pengganti TPXO9/FES (keduanya perlu registrasi akun); konstanta harmonik tidak bergantung waktu |
# | — | Suhu & salinitas WOA23, dekade 2005–2014 (A5B4) dan 2015–2022 (B5C2), rata-rata tahunan | NOAA NCEI | 1° | hanya untuk profil frekuensi apung N(z); paling dekat dengan periode 2005–2024 |
#
# Unduhan otomatis bila file belum ada (±700 MB untuk HAMTIDE global).

# %%
URL = {
    "etopo2022_15s_sawu.nc": "https://coastwatch.pfeg.noaa.gov/erddap/griddap/ETOPO_2022_v1_15s.nc?z%5B(-11.75):1:(-7.25)%5D%5B(118.25):1:(126.75)%5D",
    **{f"HAMcurrent11a_{c}.nc": f"https://icdc.cen.uni-hamburg.de/thredds/fileServer/ftpthredds/hamtide/HAMcurrent11a_{c}.nc" for c in KONST},
    **{f"woa23_{d}_{v}00_01.nc": f"https://www.ncei.noaa.gov/data/oceans/woa/WOA23/DATA/{V}/netcdf/{d}/1.00/woa23_{d}_{v}00_01.nc"
       for d in ("A5B4", "B5C2") for v, V in (("t", "temperature"), ("s", "salinity"))},
}
for fn, url in URL.items():
    p = os.path.join(RAW, fn)
    if not os.path.exists(p):
        print("unduh", fn)
        subprocess.run(["curl", "-s", "-L", "-o", p, url], check=True)
print("data mentah lengkap:", sorted(os.listdir(RAW)))

# %% [markdown]
# ### 1a. Batimetri
# ETOPO memberi elevasi `z` (negatif = laut). Kedalaman h = −z untuk sel laut.

# %%
bat = xr.open_dataset(os.path.join(RAW, "etopo2022_15s_sawu.nc")).z.sel(
    longitude=slice(LON0, LON1), latitude=slice(LAT0, LAT1)).astype("float32")
h_fine = (-bat).where(bat < 0)            # kedalaman (m), NaN di darat
lonf, latf = bat.longitude.values, bat.latitude.values
print(f"batimetri {bat.shape}, kedalaman maks {float(h_fine.max()):.0f} m")

# %% [markdown]
# ### 1b. Arus pasut HAMTIDE11a
# Tiap konstituen berisi amplitudo (cm/s) dan fase Greenwich (°) untuk u (timur) dan v (utara).
# Disimpan sebagai bilangan kompleks hc = A·exp(−iφ) dalam m/s.

# %%
hc_u, hc_v = {}, {}
for c in KONST:
    d = xr.open_dataset(os.path.join(RAW, f"HAMcurrent11a_{c}.nc")).sel(LON=slice(LON0, LON1), LAT=slice(LAT0, LAT1))
    hc_u[c] = (d.UAMP / 100 * np.exp(-1j * np.deg2rad(d.UPHA))).values
    hc_v[c] = (d.VAMP / 100 * np.exp(-1j * np.deg2rad(d.VPHA))).values
lonc, latc = d.LON.values, d.LAT.values
LONc, LATc = np.meshgrid(lonc, latc)
# Sel dengan amplitudo 0 atau NaN dianggap darat/di luar model
valid_tide = np.isfinite(hc_u["m2"]) & (np.abs(hc_u["m2"]) + np.abs(hc_v["m2"]) > 0)
print("grid pasut", LONc.shape, "sel valid", int(valid_tide.sum()))

# Simpan potongan wilayah (data olahan)
tide_ds = xr.Dataset(coords={"lat": latc, "lon": lonc, "konstituen": KONST})
for comp, hc in (("u", hc_u), ("v", hc_v)):
    arr = np.stack([hc[c] for c in KONST])
    tide_ds[f"{comp}_amp"] = (("konstituen", "lat", "lon"), (np.abs(arr) * 100).astype("float32"), {"units": "cm s-1"})
    tide_ds[f"{comp}_fase"] = (("konstituen", "lat", "lon"), (np.rad2deg(-np.angle(arr)) % 360).astype("float32"), {"units": "derajat (Greenwich lag)"})
tide_ds.attrs = {"sumber": "HAMTIDE11a (Taguchi et al., 2014), ICDC Univ. Hamburg", "wilayah": "118.5–126.5E, 11.5–7.5S"}
tide_ds.to_netcdf(os.path.join(OUT, "arus_pasut_hamtide11a_sawu.nc"))

# %% [markdown]
# ### 1c. Profil N(z) dari WOA23
# N² dihitung dengan TEOS-10 (`gsw.Nsquared`) dari T dan S rata-rata tahunan per sel 1°, lalu dirata-ratakan
# untuk seluruh sel laut di wilayah kajian dan untuk dua dekade (2005–2014, 2015–2022).

# %%
def n2_profile(dek):
    T = xr.open_dataset(os.path.join(RAW, f"woa23_{dek}_t00_01.nc"), decode_times=False).t_an.isel(time=0)
    S = xr.open_dataset(os.path.join(RAW, f"woa23_{dek}_s00_01.nc"), decode_times=False).s_an.isel(time=0)
    T = T.sel(lon=slice(LON0, LON1), lat=slice(LAT0, LAT1)); S = S.sel(lon=slice(LON0, LON1), lat=slice(LAT0, LAT1))
    z = T.depth.values
    prof = []
    for j in range(T.lat.size):
        for i in range(T.lon.size):
            t, s = T.values[:, j, i], S.values[:, j, i]
            ok = np.isfinite(t) & np.isfinite(s)
            if ok.sum() < 5:
                continue
            p = gsw.p_from_z(-z[ok], T.lat.values[j])
            SA = gsw.SA_from_SP(s[ok], p, T.lon.values[i], T.lat.values[j])
            CT = gsw.CT_from_t(SA, t[ok], p)
            n2, pm = gsw.Nsquared(SA, CT, p, lat=T.lat.values[j])
            zm = -gsw.z_from_p(pm, T.lat.values[j])
            prof.append(pd.Series(n2, index=np.round(zm, 1)))
    return pd.concat(prof, axis=1)

zgrid = np.concatenate([np.arange(5, 100, 5), np.arange(100, 500, 25), np.arange(500, 2000, 50), np.arange(2000, 5601, 100)]).astype(float)
N2 = {}
for dek in ("A5B4", "B5C2"):
    P = n2_profile(dek)
    med = P.median(axis=1, skipna=True).sort_index()      # median antarsel lebih tahan terhadap pencilan
    N2[dek] = np.interp(zgrid, med.index.values, med.values)
n2 = 0.5 * (N2["A5B4"] + N2["B5C2"])
# penghalusan vertikal: 5 titik di semua kedalaman, lalu 9 titik (±400 m) di bawah 2000 m
# karena hanya sedikit sel WOA yang sedalam itu (lapisan dalam lebih berisik); batas bawah positif (stabil)
n2s = np.convolve(np.pad(n2, 2, mode="edge"), np.ones(5) / 5, mode="valid")
n2d = np.convolve(np.pad(n2s, 4, mode="edge"), np.ones(9) / 9, mode="valid")
n2s = np.where(zgrid > 2000, n2d, n2s)
n2s = np.maximum(n2s, 1e-8)
Nz = np.sqrt(n2s)
prof_df = pd.DataFrame({"kedalaman_m": zgrid, "N2_2005_2014_s-2": N2["A5B4"], "N2_2015_2022_s-2": N2["B5C2"],
                        "N2_rerata_halus_s-2": n2s, "N_rad_s-1": Nz, "N_siklus_per_jam": Nz * 3600 / (2 * np.pi)})
prof_df.to_csv(os.path.join(OUT, "profil_N_woa23_sawu.csv"), index=False, float_format="%.4e")
print(prof_df.iloc[[0, 10, 30, 50, 70, 90, -1]].to_string(index=False))

# %% [markdown]
# ## 2. Kemiringan dasar laut dan kemiringan karakteristik internal tide
#
# Kemiringan sinar (karakteristik) internal tide untuk frekuensi ω:
#
# $$c=\tan\theta=\sqrt{\frac{\omega^{2}-f^{2}}{N^{2}-\omega^{2}}}$$
#
# dengan f = 2Ω sin φ. Rasio kekritisan topografi:
#
# $$\alpha=\frac{s}{c}=\frac{|\nabla h|}{c}$$
#
# α < 1 subkritis, α ≈ 1 kritis (energi internal tide terfokus di dekat dasar → potensi mixing kuat),
# α > 1 superkritis (energi dipantulkan kembali ke arah laut dalam). N dievaluasi pada kedalaman dasar laut lokal.
# Batimetri dihaluskan dengan filter Gauss σ = 4 sel (≈ 1,8 km) sebelum gradien dihitung untuk meredam derau grid.

# %%
R_E = 6371e3
lat_rad = np.deg2rad(latf)[:, None]
dy = R_E * np.deg2rad(np.diff(latf).mean())
dx = R_E * np.deg2rad(np.diff(lonf).mean()) * np.cos(lat_rad)
z_s = gaussian_filter(np.where(np.isfinite(h_fine.values), h_fine.values, 0.0), sigma=4)
dhdy, dhdx_idx = np.gradient(z_s, axis=0), np.gradient(z_s, axis=1)
slope = np.hypot(dhdx_idx / dx, dhdy / dy)
slope = np.where(np.isfinite(h_fine.values) & (h_fine.values > 20), slope, np.nan)

f_fine = 2 * OMEGA_E * np.abs(np.sin(lat_rad))
N_bot = np.interp(h_fine.values, zgrid, Nz, left=Nz[0], right=Nz[-1])
def char_slope(w):
    c = np.sqrt((w**2 - f_fine**2) / np.maximum(N_bot**2 - w**2, 1e-12))
    return np.where(N_bot > w, c, np.nan)
c_M2, c_K1 = char_slope(W_M2), char_slope(W_K1)
alpha_M2, alpha_K1 = slope / c_M2, slope / c_K1
print("median c_M2 =", np.nanmedian(c_M2), " median kemiringan dasar =", np.nanmedian(slope))

# %% [markdown]
# ## 3. Arus pasut 2005–2024
# * **U_M2** = sumbu semi-mayor elips arus M2 (definisi klasik Simpson–Hunter).
# * **U_eq** = amplitudo ekuivalen dari sintesis per jam 1 Jan 2005 – 31 Des 2024 dengan 8 konstituen dan koreksi nodal (pyTMD):
#
# $$U_{eq}=\left(\frac{3\pi}{4}\,\overline{|\mathbf{u}|^{3}}\right)^{1/3}$$
#
# Untuk arus pasut murni satu konstituen berlaku $\overline{|u|^3}=\tfrac{4}{3\pi}U^3$, jadi U_eq sebanding dengan U_M2,
# tetapi ikut memperhitungkan komponen diurnal (K1, O1) yang besar di perairan Indonesia serta siklus purnama–perbani.

# %%
def semimajor(u, v):
    wp = (u + 1j * v) / 2
    wm = (np.conj(u) + 1j * np.conj(v)) / 2
    return np.abs(wp) + np.abs(wm)

U_M2 = np.where(valid_tide, semimajor(hc_u["m2"], hc_v["m2"]), np.nan)

pts = np.where(valid_tide.ravel())[0]
Hu = np.stack([hc_u[c].ravel()[pts] for c in KONST])     # (8, npt)
Hv = np.stack([hc_v[c].ravel()[pts] for c in KONST])
MJD_1992 = 48622.0
jam = pd.date_range(PERIODE[0], PERIODE[1] + " 23:00", freq="h")
sum_s3 = np.zeros(pts.size); sum_n = 0
sum_s3_bulan = {}           # (tahun, bulan) -> jumlah |u|^3 per titik
qspeed = np.zeros(pts.size)
for th in range(2005, 2025):
    tt = jam[jam.year == th]
    mjd = MJD_1992 + (tt - pd.Timestamp("1992-01-01")).total_seconds().values / 86400
    pu, pf, G = pyTMD.constituents.arguments(mjd, KONST, corrections="GOT")
    E = pf * np.exp(1j * (np.deg2rad(G) + pu))          # (nt, 8)
    u = np.real(E @ Hu).astype("float32"); v = np.real(E @ Hv).astype("float32")
    spd = np.hypot(u, v); s3 = spd**3
    sum_s3 += s3.sum(0); sum_n += len(tt)
    qspeed = np.maximum(qspeed, np.percentile(spd, 99, axis=0))
    for m in range(1, 13):
        sel = (tt.month == m)
        sum_s3_bulan[(th, m)] = s3[sel].mean(0)
mean_s3 = sum_s3 / sum_n
U_eq = np.full(valid_tide.size, np.nan); U_eq[pts] = (3 * np.pi / 4 * mean_s3) ** (1 / 3); U_eq = U_eq.reshape(valid_tide.shape)
U_p99 = np.full(valid_tide.size, np.nan); U_p99[pts] = qspeed; U_p99 = U_p99.reshape(valid_tide.shape)
print(f"U_M2 maks {np.nanmax(U_M2):.2f} m/s; U_eq maks {np.nanmax(U_eq):.2f} m/s")

# %% [markdown]
# ## 4. Parameter Simpson–Hunter
#
# $$S=\log_{10}\!\left(\frac{h}{U^{3}}\right)\qquad [h]=\mathrm{m},\;[U]=\mathrm{m\,s^{-1}}$$
#
# h = rata-rata kedalaman ETOPO di dalam tiap sel 1/8° (sel dengan < 50% laut dibuang).
# Ambang yang dipakai: h/U³ ≈ 70 m⁻² s³ (S ≈ 1,85; Garrett dkk., 1978) dan S = 2,0 (Yao dkk., 2012).
# S di bawah ambang → kolom air dapat diaduk penuh oleh gesekan dasar pasut; di atas ambang → stratifikasi bertahan.
# Kriteria ini dirumuskan untuk laut dangkal paparan, jadi di selat dalam (ratusan–ribuan meter) nilainya selalu besar
# dan mixing harus dinilai lewat internal tide (bagian 2).

# %%
half = 1 / 16
h_cell = np.full(LONc.shape, np.nan); frac = np.zeros(LONc.shape)
hv = h_fine.values
for j, la in enumerate(latc):
    jj = (latf >= la - half) & (latf < la + half)
    for i, lo in enumerate(lonc):
        ii = (lonf >= lo - half) & (lonf < lo + half)
        blk = hv[np.ix_(jj, ii)]
        if blk.size:
            frac[j, i] = np.isfinite(blk).mean()
            if frac[j, i] >= 0.5:
                h_cell[j, i] = np.nanmean(blk)
ok = valid_tide & np.isfinite(h_cell)
S_M2 = np.where(ok, np.log10(h_cell / U_M2**3), np.nan)
S_eq = np.where(ok, np.log10(h_cell / U_eq**3), np.nan)

mix = xr.Dataset(
    {"h": (("lat", "lon"), h_cell, {"units": "m", "long_name": "kedalaman rata-rata sel (ETOPO 2022)"}),
     "fraksi_laut": (("lat", "lon"), frac),
     "U_M2": (("lat", "lon"), U_M2, {"units": "m s-1", "long_name": "semi-mayor elips arus M2"}),
     "U_eq": (("lat", "lon"), U_eq, {"units": "m s-1", "long_name": "amplitudo ekuivalen 8 konstituen, 2005-2024"}),
     "U_p99": (("lat", "lon"), U_p99, {"units": "m s-1", "long_name": "persentil 99 kecepatan arus pasut (maks tahunan), 2005-2024"}),
     "log10_h_U3_M2": (("lat", "lon"), S_M2, {"units": "log10(m-2 s3)"}),
     "log10_h_U3_eq": (("lat", "lon"), S_eq, {"units": "log10(m-2 s3)"})},
    coords={"lat": latc, "lon": lonc})
mix.attrs = {"periode_sintesis": "2005-01-01 s.d. 2024-12-31, per jam", "konstituen": ",".join(KONST)}
mix.to_netcdf(os.path.join(OUT, "grid_h_U3_sawu_0125deg.nc"))

alpha_ds = xr.Dataset(
    {"kedalaman": (("lat", "lon"), hv.astype("float32"), {"units": "m"}),
     "kemiringan_dasar": (("lat", "lon"), slope.astype("float32"), {"units": "-", "long_name": "|grad h| setelah filter Gauss sigma=4 sel"}),
     "N_dasar": (("lat", "lon"), N_bot.astype("float32"), {"units": "rad s-1"}),
     "c_M2": (("lat", "lon"), c_M2.astype("float32")), "c_K1": (("lat", "lon"), c_K1.astype("float32")),
     "alpha_M2": (("lat", "lon"), alpha_M2.astype("float32")), "alpha_K1": (("lat", "lon"), alpha_K1.astype("float32"))},
    coords={"lat": latf, "lon": lonf})
alpha_ds.to_netcdf(os.path.join(OUT, "grid_alpha_internal_tide_15s.nc"),
                   encoding={v: {"zlib": True, "complevel": 4} for v in alpha_ds.data_vars})

# %% [markdown]
# ## 5. Penampang Selat Ombai dan Selat Sumba
# Penampang ditarik tegak lurus selat, dari pantai ke pantai:
# * **Ombai**: 125,00°BT, dari pantai selatan Alor ke pantai utara Timor.
# * **Sumba**: 120,00°BT, dari pantai utara Sumba ke pantai selatan Flores (bagian tersempit selat).

# %%
def penampang(p0, p1, n=600):
    lo = np.linspace(p0[0], p1[0], n); la = np.linspace(p0[1], p1[1], n)
    sel = dict(longitude=xr.DataArray(lo, dims="s"), latitude=xr.DataArray(la, dims="s"))
    zz = bat.sel(**sel, method="nearest").values
    da = alpha_ds.rename(lat="latitude", lon="longitude")
    aM2 = da.alpha_M2.sel(**sel, method="nearest").values; aK1 = da.alpha_K1.sel(**sel, method="nearest").values
    sl = da.kemiringan_dasar.sel(**sel, method="nearest").values; cM2 = da.c_M2.sel(**sel, method="nearest").values
    dist = np.r_[0, np.cumsum(np.hypot(np.diff(lo) * 111.32 * np.cos(np.deg2rad(la[:-1])), np.diff(la) * 110.57))]
    df = pd.DataFrame({"jarak_km": dist, "lon": lo, "lat": la, "kedalaman_m": -zz, "kemiringan_dasar": sl,
                       "c_M2": cM2, "alpha_M2": aM2, "alpha_K1": aK1})
    # potong ke bagian laut di antara dua garis pantai
    wet = np.where(zz < 0)[0]
    return df.iloc[wet.min():wet.max() + 1].reset_index(drop=True)

SEC = {"Selat Ombai (125,00°BT)": ((125.00, -8.30), (125.00, -9.10)),
       "Selat Sumba (120,00°BT)": ((120.00, -8.80), (120.00, -9.40))}
sec_df = {}
for k, (a, b) in SEC.items():
    df = penampang(a, b); df["jarak_km"] -= df.jarak_km.iloc[0]; sec_df[k] = df
    df.to_csv(os.path.join(TAB, "penampang_" + k.split()[1].lower() + ".csv"), index=False, float_format="%.5g")
    print(k, f"lebar {df.jarak_km.iloc[-1]:.1f} km, kedalaman maks {df.kedalaman_m.max():.0f} m, "
          f"luas penampang {np.trapezoid(df.kedalaman_m.clip(lower=0), df.jarak_km*1000)/1e6:.1f} km²")

# %% [markdown]
# ## 6. Lokasi penting
# Statistik dihitung di dalam kotak tiap lokasi: kedalaman, U (dari grid 1/8°), S, dan fraksi luas dasar laut yang
# hampir kritis (0,8 ≤ α ≤ 1,2) untuk M2 dan K1 (dari grid 15″, hanya h > 100 m).

# %%
LOK = {
    "Selat Ombai (Alor–Timor)":        (124.55, 125.15, -8.95, -8.42),
    "Ambang Alor–Atauro":              (125.15, 125.50, -8.42, -8.20),
    "Celah Atauro–Timor":              (125.50, 125.90, -8.60, -8.35),
    "Selat Sumba (bagian sempit)":     (119.75, 120.30, -9.30, -8.85),
    "Selat Sumba (pintu barat)":       (118.90, 119.60, -9.45, -8.95),
    "Lereng utara Sumba–Sawu":         (120.30, 121.50, -9.60, -9.00),
    "Laut Sawu tengah (pembanding)":   (121.50, 122.50, -10.00, -9.30),
    "Selat Sape–Komodo (pembanding)":  (119.15, 119.45, -8.80, -8.40),
}
rows = []
for nama, (x0, x1, y0, y1) in LOK.items():
    mc = (LONc >= x0) & (LONc <= x1) & (LATc >= y0) & (LATc <= y1) & np.isfinite(S_eq)
    mf_lon = (lonf >= x0) & (lonf <= x1); mf_lat = (latf >= y0) & (latf <= y1)
    hh = hv[np.ix_(mf_lat, mf_lon)]; aa = alpha_M2[np.ix_(mf_lat, mf_lon)]; ak = alpha_K1[np.ix_(mf_lat, mf_lon)]
    deep = np.isfinite(hh) & (hh > 100) & np.isfinite(aa)
    rows.append({
        "lokasi": nama, "lon_min": x0, "lon_maks": x1, "lat_min": y0, "lat_maks": y1,
        "n_sel_pasut": int(mc.sum()),
        "h_median_m": np.nanmedian(hh), "h_maks_m": np.nanmax(hh),
        "U_M2_maks_m_s": np.nanmax(U_M2[mc]) if mc.any() else np.nan,
        "U_eq_maks_m_s": np.nanmax(U_eq[mc]) if mc.any() else np.nan,
        "U_p99_maks_m_s": np.nanmax(U_p99[mc]) if mc.any() else np.nan,
        "log10_h_U3_eq_min": np.nanmin(S_eq[mc]) if mc.any() else np.nan,
        "log10_h_U3_eq_median": np.nanmedian(S_eq[mc]) if mc.any() else np.nan,
        "log10_h_U3_M2_min": np.nanmin(S_M2[mc]) if mc.any() else np.nan,
        "kemiringan_dasar_median": np.nanmedian(slope[np.ix_(mf_lat, mf_lon)][deep]),
        "alpha_M2_median": np.nanmedian(aa[deep]),
        "fraksi_kritis_M2_pct": 100 * np.mean((aa[deep] >= 0.8) & (aa[deep] <= 1.2)),
        "fraksi_superkritis_M2_pct": 100 * np.mean(aa[deep] > 1.2),
        "fraksi_kritis_K1_pct": 100 * np.mean((ak[deep] >= 0.8) & (ak[deep] <= 1.2)),
    })
tab = pd.DataFrame(rows)
tab.to_csv(os.path.join(TAB, "tabel_lokasi_penting.csv"), index=False, float_format="%.6g")
tab.round(2)

# %% [markdown]
# ### h/U³ tepat di sel pasut yang dilalui penampang
# `U_perlu_S2` = kecepatan arus yang dibutuhkan agar log10(h/U³) turun ke 2 pada kedalaman itu: U = (h/100)^(1/3).

# %%
hu_rows = []
for nama, lo, (a, b) in (("Selat Ombai", 125.0, (-9.0, -8.4)), ("Selat Sumba", 120.0, (-9.4, -8.8))):
    s = mix.sel(lon=lo).sel(lat=slice(a, b))
    df = s[["h", "U_M2", "U_eq", "U_p99", "log10_h_U3_M2", "log10_h_U3_eq"]].to_dataframe().dropna().reset_index()
    df.insert(0, "selat", nama)
    df["log10_h_Up99_3"] = np.log10(df.h / df.U_p99**3)
    df["U_perlu_S2_m_s"] = (df.h / 100) ** (1 / 3)
    hu_rows.append(df)
hu_tab = pd.concat(hu_rows)
hu_tab.to_csv(os.path.join(TAB, "tabel_h_U3_penampang.csv"), index=False, float_format="%.4g")
hu_tab.round(3)

# %% [markdown]
# ## 7. Deret waktu bulanan 2005–2024 (untuk dashboard)
# U_eq bulanan di sel pasut terkuat tiap lokasi. Variasinya murni astronomis (purnama–perbani, deklinasi bulan,
# siklus nodal 18,61 tahun), tidak dipengaruhi IOD/ENSO.

# %%
ts, sel_lok = {}, {}
idx_pts = {p: k for k, p in enumerate(pts)}
for nama, (x0, x1, y0, y1) in LOK.items():
    mc = (LONc >= x0) & (LONc <= x1) & (LATc >= y0) & (LATc <= y1) & np.isfinite(S_eq)
    if not mc.any():
        continue
    flat = np.where(mc.ravel())[0]
    best = flat[np.nanargmax(U_eq.ravel()[flat])]
    k = idx_pts[best]
    ts[nama] = [(3 * np.pi / 4 * sum_s3_bulan[(y, m)][k]) ** (1 / 3) for y in range(2005, 2025) for m in range(1, 13)]
    sel_lok[nama] = (float(LONc.ravel()[best]), float(LATc.ravel()[best]))
tgl = pd.date_range("2005-01-01", "2024-12-01", freq="MS")
ts_df = pd.DataFrame(ts, index=tgl)
ts_df.index.name = "bulan"
ts_df.to_csv(os.path.join(TAB, "deret_waktu_U_eq_bulanan_2005_2024.csv"), float_format="%.4f")
pd.DataFrame(sel_lok, index=["lon_sel", "lat_sel"]).T.to_csv(os.path.join(TAB, "koordinat_sel_deret_waktu.csv"))
tahunan = ts_df.groupby(ts_df.index.year).mean()
print((100 * (tahunan.max() / tahunan.min() - 1)).round(1).rename("rentang U_eq tahunan (%)"))

# %% [markdown]
# ## 8. Gambar

# %%
def peta_dasar(ax, zoom=None):
    ax.contourf(lonf, latf, np.where(bat.values >= 0, 1, np.nan), levels=[0.5, 1.5], colors=["#d9d4c7"])
    ax.contour(lonf, latf, bat.values, levels=[0], colors="k", linewidths=0.4)
    ax.set_xlabel("Bujur (°BT)"); ax.set_ylabel("Lintang (°)")
    ax.set_aspect(1 / np.cos(np.deg2rad(-9.5)))
    if zoom:
        ax.set_xlim(zoom[0], zoom[1]); ax.set_ylim(zoom[2], zoom[3])

# Gambar 1: batimetri + penampang + lokasi
fig, ax = plt.subplots(figsize=(10, 5.6))
lev = [0, 100, 200, 500, 1000, 1500, 2000, 2500, 3000, 3500, 4000, 5000]
cf = ax.contourf(lonf, latf, hv, levels=lev, cmap=cmocean.cm.deep, extend="max")
ax.contour(lonf, latf, hv, levels=[200, 1000, 2000, 3000], colors="w", linewidths=0.3, alpha=0.6)
peta_dasar(ax)
for k, df in sec_df.items():
    ax.plot(df.lon, df.lat, "r-", lw=2.5)
    ax.text(df.lon.iloc[-1] + 0.06, df.lat.iloc[-1] - 0.12, k.split(" (")[0], color="r", fontsize=8, weight="bold")
for nama, (x0, x1, y0, y1) in LOK.items():
    ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec="orange", lw=1, ls="--"))
ax.text(122.0, -9.7, "LAUT SAWU", color="w", ha="center", fontsize=9, style="italic")
cb = plt.colorbar(cf, ax=ax, shrink=0.85); cb.set_label("Kedalaman (m)")
ax.set_title("Batimetri wilayah kajian, penampang (merah) dan kotak lokasi analisis (oranye)\nSumber: ETOPO 2022 v1 15″ (NOAA NCEI)")
fig.savefig(os.path.join(FIG, "G1_peta_batimetri_penampang.png"), bbox_inches="tight"); plt.close(fig)

# Gambar 2: penampang
fig, axs = plt.subplots(2, 1, figsize=(9, 7.5))
for ax, (k, df) in zip(axs, sec_df.items()):
    ax.fill_between(df.jarak_km, df.kedalaman_m, df.kedalaman_m.max() * 1.08, color="#8c7b6b")
    ax.plot(df.jarak_km, df.kedalaman_m, "k", lw=1)
    ax.invert_yaxis(); ax.set_ylim(df.kedalaman_m.max() * 1.08, 0)
    ax.set_ylabel("Kedalaman (m)"); ax.set_xlabel("Jarak dari pantai utara (km)")
    ax2 = ax.twinx()
    ax2.semilogy(df.jarak_km, df.alpha_M2, color="tab:red", lw=1, label="α M2")
    ax2.semilogy(df.jarak_km, df.alpha_K1, color="tab:blue", lw=1, alpha=0.7, label="α K1")
    ax2.axhspan(0.8, 1.2, color="gold", alpha=0.35, label="hampir kritis (0,8–1,2)")
    ax2.set_ylabel("α = s / c (skala log)"); ax2.set_ylim(0.01, 100); ax2.legend(loc="lower right", fontsize=7)
    ax.set_title(f"{k}: lebar {df.jarak_km.iloc[-1]:.0f} km, kedalaman maks {df.kedalaman_m.max():.0f} m")
fig.suptitle("Penampang batimetri dan rasio kekritisan topografi internal tide (ETOPO 2022, N dari WOA23 2005–2022)", fontsize=9)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "G2_penampang_ombai_sumba.png"), bbox_inches="tight"); plt.close(fig)

# Gambar 3: arus pasut
fig, axs = plt.subplots(1, 2, figsize=(13, 4.2))
for ax, (arr, judul) in zip(axs, ((U_M2, "Semi-mayor elips arus M2, U_M2"), (U_eq, "Amplitudo ekuivalen 8 konstituen, U_eq (2005–2024)"))):
    pm = ax.pcolormesh(lonc, latc, arr, cmap=cmocean.cm.speed, vmin=0, vmax=0.8, shading="nearest")
    peta_dasar(ax); ax.set_title(judul)
    plt.colorbar(pm, ax=ax, shrink=0.8, label="m s⁻¹")
fig.suptitle("Arus pasut barotropik rata-rata kedalaman — HAMTIDE11a (1/8°)", fontsize=9)
fig.savefig(os.path.join(FIG, "G3_peta_arus_pasut.png"), bbox_inches="tight"); plt.close(fig)

# Gambar 4: h/U^3
fig, ax = plt.subplots(figsize=(10, 5.4))
levs = [0, 1, 1.5, 1.85, 2, 2.5, 3, 4, 5, 6, 7]
cmap = plt.get_cmap("RdYlBu", len(levs) - 1)
pm = ax.pcolormesh(lonc, latc, S_eq, cmap=cmap, norm=BoundaryNorm(levs, cmap.N), shading="nearest")
ax.contour(lonc, latc, S_eq, levels=[1.85, 2.0], colors=["k", "k"], linestyles=["--", "-"], linewidths=1)
peta_dasar(ax)
for k, (a, b) in SEC.items():
    ax.plot([a[0], b[0]], [a[1], b[1]], "m-", lw=1.5)
cb = plt.colorbar(pm, ax=ax, shrink=0.85); cb.set_label("log₁₀(h/U³)  [m⁻² s³]")
ax.set_title("Parameter Simpson–Hunter log₁₀(h/U_eq³); garis hitam: ambang 1,85 (putus) dan 2,0 (utuh)\n"
             "biru = kolom air cenderung terstratifikasi, merah = cenderung teraduk penuh oleh pasut")
fig.savefig(os.path.join(FIG, "G4_peta_h_U3.png"), bbox_inches="tight"); plt.close(fig)

# Gambar 5: alpha M2 (peta penuh + 2 zoom)
cm3 = ListedColormap(["#4575b4", "#ffd92f", "#d73027"])
norm3 = BoundaryNorm([0, 0.8, 1.2, 1e9], 3)
fig = plt.figure(figsize=(12, 8.5))
ax0 = fig.add_subplot(2, 1, 1); ax1 = fig.add_subplot(2, 2, 3); ax2 = fig.add_subplot(2, 2, 4)
for ax, zoom, ttl in ((ax0, None, "Wilayah kajian"), (ax1, (124.4, 126.0, -9.2, -8.0), "Selat Ombai"), (ax2, (118.8, 120.8, -9.6, -8.7), "Selat Sumba")):
    st = 2 if zoom is None else 1
    pm = ax.pcolormesh(lonf[::st], latf[::st], np.where(hv > 100, alpha_M2, np.nan)[::st, ::st], cmap=cm3, norm=norm3, shading="nearest", rasterized=True)
    peta_dasar(ax, zoom); ax.set_title(f"α M2 — {ttl}")
    if zoom:
        for k, (a, b) in SEC.items():
            ax.plot([a[0], b[0]], [a[1], b[1]], "k-", lw=1.5)
cb = fig.colorbar(pm, ax=[ax0, ax1, ax2], shrink=0.6, ticks=[0.4, 1.0, 1.6])
cb.ax.set_yticklabels(["subkritis\n(α<0,8)", "hampir kritis\n(0,8–1,2)", "superkritis\n(α>1,2)"])
fig.suptitle("Kemiringan dasar laut dibandingkan kemiringan sinar internal tide M2 (α = s/c), hanya h > 100 m", fontsize=10)
fig.savefig(os.path.join(FIG, "G5_peta_alpha_internal_tide_M2.png"), bbox_inches="tight"); plt.close(fig)

# Gambar 6: profil N dan c
fig, axs = plt.subplots(1, 2, figsize=(8, 5), sharey=True)
axs[0].semilogx(np.sqrt(np.maximum(N2["A5B4"], 1e-9)), zgrid, label="2005–2014", alpha=0.7)
axs[0].semilogx(np.sqrt(np.maximum(N2["B5C2"], 1e-9)), zgrid, label="2015–2022", alpha=0.7)
axs[0].semilogx(Nz, zgrid, "k", lw=2, label="rerata halus (dipakai)")
axs[0].axvline(W_M2, color="r", ls="--", lw=0.8); axs[0].text(W_M2 * 1.1, 5000, "ω M2", color="r")
axs[0].set_xlabel("N (rad s⁻¹)"); axs[0].set_ylabel("Kedalaman (m)"); axs[0].invert_yaxis(); axs[0].legend(fontsize=7)
f0 = 2 * OMEGA_E * np.sin(np.deg2rad(9.5))
for w, lbl in ((W_M2, "M2"), (W_K1, "K1")):
    axs[1].semilogx(np.sqrt((w**2 - f0**2) / (Nz**2 - w**2)), zgrid, label=lbl)
axs[1].set_xlabel("Kemiringan sinar c (–), φ = 9,5°LS"); axs[1].legend()
fig.suptitle("Frekuensi apung N(z) Laut Sawu (WOA23) dan kemiringan sinar internal tide", fontsize=9)
fig.savefig(os.path.join(FIG, "G6_profil_N_dan_c.png"), bbox_inches="tight"); plt.close(fig)

# Gambar 7: deret waktu
fig, ax = plt.subplots(figsize=(10, 3.6))
for k in ["Selat Ombai (Alor–Timor)", "Ambang Alor–Atauro", "Selat Sumba (bagian sempit)", "Selat Sumba (pintu barat)"]:
    if k in ts_df:
        ax.plot(ts_df.index, ts_df[k], lw=0.8, label=k)
ax.set_ylabel("U_eq bulanan (m s⁻¹)"); ax.set_xlabel("Tahun"); ax.legend(fontsize=7, ncol=2); ax.grid(alpha=0.3)
ax.set_title("Amplitudo ekuivalen arus pasut bulanan 2005–2024 (sintesis HAMTIDE11a + koreksi nodal) di sel terkuat tiap lokasi")
fig.savefig(os.path.join(FIG, "G7_deret_waktu_U_2005_2024.png"), bbox_inches="tight"); plt.close(fig)
print("gambar tersimpan:", sorted(os.listdir(FIG)))

# %% [markdown]
# ## 9. Angka ringkas untuk dashboard / kalkulator what-if

# %%
ring = {}
for k, df in sec_df.items():
    ring[k] = {"lebar_km": round(df.jarak_km.iloc[-1], 1), "kedalaman_maks_m": round(df.kedalaman_m.max()),
               "luas_penampang_km2": round(np.trapezoid(df.kedalaman_m.clip(lower=0), df.jarak_km * 1000) / 1e6, 2),
               "pct_dasar_hampir_kritis_M2": round(100 * np.nanmean((df.alpha_M2 >= 0.8) & (df.alpha_M2 <= 1.2)), 1),
               "pct_dasar_superkritis_M2": round(100 * np.nanmean(df.alpha_M2 > 1.2), 1)}
for _, r in tab.iterrows():
    ring[r.lokasi] = {c: (None if pd.isna(r[c]) else round(float(r[c]), 3)) for c in tab.columns if c not in ("lokasi",)}
ring["_catatan"] = {"what_if": "dS = log10(h/U^3) berubah sebesar -3*log10(U_baru/U_lama); U naik 26% -> S turun 0,30",
                    "ambang_S": [1.85, 2.0], "c_M2_median": float(np.nanmedian(c_M2)), "c_K1_median": float(np.nanmedian(c_K1))}
with open(os.path.join(TAB, "angka_utama_azka.json"), "w") as fjs:
    json.dump(ring, fjs, indent=1, ensure_ascii=False)
print(json.dumps(ring, indent=1, ensure_ascii=False)[:3000])
