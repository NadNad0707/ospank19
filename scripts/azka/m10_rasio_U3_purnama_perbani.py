# M10 — Rasio U³ purnama / perbani di Selat Ombai dan Selat Sumba (HAMTIDE11a, 2005–2024)
# Jalankan dari folder notebook/ setelah notebook utama (memakai data_mentah/ yang sama).
#
# Tiga cara hitung:
#  (a) harmonik  : ((U_M2 + U_S2) / (U_M2 - U_S2))^3, U = semi-mayor elips (hanya M2+S2, definisi buku teks)
#  (b) energi    : rata-rata |u|^3 per 25 jam; per siklus purnama-perbani (14,77 hari) diambil maks/min, lalu median 2005–2024
#  (c) puncak    : (kecepatan maks harian)^3; maks/min per siklus 14,77 hari, median 2005–2024
# (b) dan (c) memakai 8 konstituen + koreksi nodal, jadi ikut memasukkan pengaruh diurnal (K1, O1).
import os
import numpy as np, pandas as pd, xarray as xr
import pyTMD.constituents

ROOT = os.path.abspath(os.path.join(os.getcwd(), "..")) if os.path.basename(os.getcwd()) == "notebook" else os.getcwd()
RAW, TAB = os.path.join(ROOT, "data_mentah"), os.path.join(ROOT, "tabel")
KONST = ["m2", "s2", "n2", "k2", "k1", "o1", "p1", "q1"]
TITIK = {  # sel pasut 1/8° yang dilalui penampang (lihat tabel_h_U3_penampang.csv) + sel terkuat kotak lokasi
    "Selat Ombai 125,000°BT 8,500°LS": (125.0, -8.5),
    "Selat Ombai 125,000°BT 8,625°LS": (125.0, -8.625),
    "Selat Ombai 125,000°BT 8,750°LS": (125.0, -8.75),
    "Ambang Alor–Atauro (sel terkuat)": None,
    "Selat Sumba 120,000°BT 8,875°LS": (120.0, -8.875),
    "Selat Sumba 120,000°BT 9,000°LS": (120.0, -9.0),
    "Selat Sumba 120,000°BT 9,125°LS": (120.0, -9.125),
    "Selat Sumba 120,000°BT 9,250°LS": (120.0, -9.25),
}
sel = pd.read_csv(os.path.join(TAB, "koordinat_sel_deret_waktu.csv"), index_col=0)
TITIK["Ambang Alor–Atauro (sel terkuat)"] = tuple(sel.loc["Ambang Alor–Atauro"])

hc = {}
for c in KONST:
    d = xr.open_dataset(os.path.join(RAW, f"HAMcurrent11a_{c}.nc"))
    hc[c] = d
def ambil(c, lo, la):
    d = hc[c].sel(LON=lo, LAT=la, method="nearest")
    u = float(d.UAMP) / 100 * np.exp(-1j * np.deg2rad(float(d.UPHA)))
    v = float(d.VAMP) / 100 * np.exp(-1j * np.deg2rad(float(d.VPHA)))
    return u, v
def semimayor(u, v):
    return abs((u + 1j * v) / 2) + abs((np.conj(u) + 1j * np.conj(v)) / 2)

jam = pd.date_range("2005-01-01", "2024-12-31 23:00", freq="h")
mjd = 48622.0 + (jam - pd.Timestamp("1992-01-01")).total_seconds().values / 86400
pu, pf, G = pyTMD.constituents.arguments(mjd, KONST, corrections="GOT")
E = pf * np.exp(1j * (np.deg2rad(G) + pu))
siklus = np.floor((jam - jam[0]).total_seconds().values / 86400 / 14.765).astype(int)

rows = []
for nama, (lo, la) in TITIK.items():
    H = {c: ambil(c, lo, la) for c in KONST}
    uM2, uS2 = semimayor(*H["m2"]), semimayor(*H["s2"])
    ra = ((uM2 + uS2) / (uM2 - uS2)) ** 3
    u = np.real(E @ np.array([H[c][0] for c in KONST])); v = np.real(E @ np.array([H[c][1] for c in KONST]))
    s = pd.Series(np.hypot(u, v), index=jam)
    e25 = (s**3).rolling(25, center=True).mean()
    dmax = (s.resample("D").max() ** 3)
    def rasio(x, idx):
        cyc = np.floor((idx - jam[0]).total_seconds().values / 86400 / 14.765).astype(int)
        g = pd.Series(x.values, index=cyc).dropna().groupby(level=0)
        r = (g.max() / g.min())[g.count() >= 0.9 * g.count().max()]
        return r
    rb = rasio(e25, e25.index); rc = rasio(dmax, dmax.index)
    rows.append({"lokasi": nama, "lon": lo, "lat": la,
                 "U_M2_m_s": uM2, "U_S2_m_s": uS2, "S2_per_M2": uS2 / uM2,
                 "a_harmonik_M2S2": ra,
                 "b_energi25j_median": rb.median(), "b_p10": rb.quantile(0.1), "b_p90": rb.quantile(0.9),
                 "c_puncak_harian_median": rc.median(), "c_p10": rc.quantile(0.1), "c_p90": rc.quantile(0.9),
                 "n_siklus": len(rb)})
tab = pd.DataFrame(rows)
tab.to_csv(os.path.join(TAB, "M10_rasio_U3_purnama_perbani.csv"), index=False, float_format="%.4g")
pd.set_option("display.width", 250)
print(tab.round(3).to_string())
