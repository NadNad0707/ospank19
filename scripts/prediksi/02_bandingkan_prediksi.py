"""
PREDIKSI 02 - Bandingkan prediksi terkunci (H3) dengan hasil olahan data kelompok.
Untuk panel 4 dashboard: "Prediksi H3, nilai data, selisih, penjelasan".

Membaca : prediksi/prediksi_terkunci.csv
          data/derived/moke/*.csv|.nc dan data/derived/nadila/*.csv
          prediksi/data_manual.yaml (nilai dari Raza/Azka untuk M6, M7, M10)
Menulis : data/derived/prediksi/tabel_prediksi_vs_data.csv  <- dibaca dashboard
          data/derived/prediksi/tabel_prediksi_vs_data.md
          data/derived/prediksi/lebar_zona_dingin.csv
          figures/prediksi/01_prediksi_vs_data.png
Jalankan setelah 'jalankan_moke.bat olah' dan 'jalankan_nadila.bat olah'.
Kolom 'penjelasan' DIISI KELOMPOK (di file data/derived/prediksi/penjelasan.yaml,
dibuat otomatis saat pertama dijalankan; isinya tidak ditimpa).
"""
import hashlib
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import xarray as xr  # noqa: E402
import yaml  # noqa: E402
from scipy.optimize import curve_fit  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import k19  # noqa: E402

c = k19.cfg()
P = k19.ROOT / "prediksi"
DM, DN = k19.DERIVED / "moke", k19.DERIVED / "nadila"
OUT = k19.DERIVED / "prediksi"
FIG = k19.FIG / "prediksi"
k19.pastikan(OUT, FIG)
k19.judul("PREDIKSI 02 - Prediksi vs data")

pred = pd.read_csv(P / "prediksi_terkunci.csv")
# cek apakah masukan berubah setelah dikunci
kunci = (P / "kunci.txt").read_text(encoding="utf-8") if (P / "kunci.txt").exists() else ""
sidik = hashlib.sha256((P / "masukan_prediksi.yaml").read_bytes()).hexdigest()
if sidik not in kunci:
    print("[!] PERINGATAN: masukan_prediksi.yaml berubah sejak prediksi dikunci.")

f_man = P / "data_manual.yaml"
manual = yaml.safe_load(f_man.read_text(encoding="utf-8")) if f_man.exists() else {}
manual = manual or {}
f_pjl = OUT / "penjelasan.yaml"
if not f_pjl.exists():
    f_pjl.write_text("# Isi penjelasan per ID prediksi (mengapa cocok / mengapa meleset).\n"
                     "# Contoh:  M5: \"Zona dingin lebih lebar dari R karena ...\"\n"
                     + "".join(f"{i}: \"\"\n" for i in pred.id), encoding="utf-8")
penjelasan = yaml.safe_load(f_pjl.read_text(encoding="utf-8")) or {}


def baca(path):
    return pd.read_csv(path) if Path(path).exists() else None


pantai = [k for k, v in c["kotak"].items() if v["jenis"] == "pantai"]
selat = [k for k, v in c["kotak"].items() if v["jenis"] == "selat"]
lab = {k: v["label"] for k, v in c["kotak"].items()}
hasil = []


def catat(id_, rincian, nilai, ket_data=""):
    hasil.append(dict(id=id_, rincian=rincian, nilai_data=nilai, keterangan_data=ket_data))


# ---------------- M1-M4: tabel puncak musiman ----------------
t = baca(DM / "tabel_puncak_musiman.csv")
if t is not None:
    for k in pantai:
        r = t[t.kotak == k].iloc[0]
        catat("M1", lab[k], r.bulan_sst_min)
        catat("M2", lab[k], r.bulan_chl_maks)
        catat("M3", lab[k], r.sst_min_C, "OSTIA 0,05°, rata-rata kotak")
        catat("M4", lab[k], r.rasio_chl_maks_min, "CMEMS L4 4 km, rata-rata kotak")

# ---------------- M5: lebar zona dingin dari OSTIA klimatologi ----------------
f_kl = DM / "ostia_klimatologi.nc"
if f_kl.exists():
    kl = xr.open_dataset(f_kl)["sst_klim_bulanan"].sel(month=8).load()
    exp_f = lambda d, A, Lw, B: A * np.exp(-d / Lw) + B  # noqa: E731
    lebar_rows = []
    for k in pantai:
        x0, x1, y0, y1 = c["kotak"][k]["batas"]
        Ls = []
        for lon in kl.lon.sel(lon=slice(x0, x1)).values:
            prof = kl.sel(lon=lon).sortby("lat", ascending=False)
            prof = prof.sel(lat=slice(y1 + 1.0, None))
            val = prof.values
            darat = np.isnan(val)
            if not darat.any():
                continue
            i_darat = np.where(darat)[0]
            i0 = i_darat.max() + 1          # sel laut pertama di selatan daratan terakhir
            if i0 >= len(val) - 5:
                continue
            lat_pantai = float(prof.lat[i_darat.max()])
            seg = val[i0:]
            d = (lat_pantai - prof.lat.values[i0:]) * 111.2
            ok = np.isfinite(seg)
            if ok.sum() < 6:
                continue
            try:
                popt, _ = curve_fit(exp_f, d[ok], seg[ok], p0=(-1.0, 80.0, seg[ok][-1]),
                                    bounds=([-10, 5, 15], [0, 1000, 35]), maxfev=5000)
                if popt[0] < -0.05:
                    # lebar hanya sah jika jauh lebih kecil dari jarak yang tercakup domain
                    sah = popt[1] < 0.8 * float(d[ok].max())
                    if sah:
                        Ls.append(popt[1])
                    lebar_rows.append(dict(kotak=k, bujur=float(lon), lintang_pantai=lat_pantai,
                                           A_pendinginan_C=popt[0], lebar_efolding_km=popt[1],
                                           sst_lepas_pantai_C=popt[2], jarak_maks_km=float(d[ok].max()),
                                           dipakai=sah))
            except Exception:
                pass
        if Ls:
            catat("M5", lab[k], float(np.median(Ls)),
                  f"median {len(Ls)} meridian; e-folding SST Agustus dari pantai (fit A·e^(−d/L)+B)")
    if lebar_rows:
        pd.DataFrame(lebar_rows).round(3).to_csv(OUT / "lebar_zona_dingin.csv", index=False)

# ---------------- M6, M7, M10: manual ----------------
for id_ in ["M6", "M7", "M10"]:
    isi = manual.get(id_)
    if isi not in (None, "", "null"):
        catat(id_, "manual", float(isi), "diisi di prediksi/data_manual.yaml")

# ---------------- M8, M9, M13: purnama-perbani ----------------
t = baca(DM / "tabel_purnama_perbani.csv")
if t is not None:
    sumber = "MUR" if (t.sumber == "MUR").any() else "OSTIA"
    t = t[t.sumber == sumber]
    for k in selat:
        s = t[(t.kotak == k) & (t.musim == "semua")]
        if len(s):
            catat("M8", lab[k], s.amplitudo_MSf_C.iloc[0], f"{sumber}, p={s.p_value.iloc[0]:.3f}")
            catat("M9", lab[k], s.hari_terdingin_relatif_purnama.iloc[0], sumber)
        jja = t[(t.kotak == k) & (t.musim == "JJA")].amplitudo_MSf_C
        djf = t[(t.kotak == k) & (t.musim == "DJF")].amplitudo_MSf_C
        if len(jja) and len(djf) and djf.iloc[0] > 0:
            catat("M13", lab[k], jja.iloc[0] / djf.iloc[0], sumber)

# ---------------- M11, M12: komposit IOD ----------------
t = baca(DM / "tabel_komposit_iod_kotak.csv")
if t is not None:
    for id_, var in [("M11", "sst"), ("M12", "chl")]:
        for musim in ["JJA", "SON"]:
            for k in pantai:
                s = t[(t.kotak == k) & (t.variabel == var) & (t.musim == musim)]
                if len(s):
                    catat(id_, f"{lab[k]} {musim}", s.anom_IODpos.iloc[0],
                          f"n={s.n_IODpos.iloc[0]} tahun, p vs netral={s.p_IODpos_vs_netral.iloc[0]}")

# ---------------- N1-N4: transpor Ombai ----------------
t = baca(DN / "transpor_ombai_statistik.csv")
if t is not None:
    r = t[t.besaran == "total_Sv"].iloc[0]
    catat("N1", "Ombai", r.rata2_Sv, "GLORYS12 harian 2005-2024")
    catat("N4", "Ombai", r.kecepatan_rata2_m_per_s, "transpor/luas seluruh penampang model")
t = baca(DN / "transpor_ombai_klimatologi.csv")
if t is not None:
    s = t.set_index("bulan")["total_Sv_mean"]
    catat("N2", "Ombai", int(s.idxmax()))
    catat("N3", "Ombai", f"{int(s.loc[1:6].idxmin())} & {int(s.loc[7:12].idxmin())}",
          "minimum Jan-Jun & Jul-Des")

# ---------------- N5-N7: Kz ----------------
t = baca(DN / "estimasi_kz.csv")
if t is not None:
    if "sumber_data" in t.columns:
        t = t[t.sumber_data == "GLORYS"]
    s = t[(t.leg == "banda->sawu") & (t.ekstrem == "S_maks")]
    if len(s):
        s = s.iloc[0]
        catat("N5", "Banda->Sawu", s.tau_hari, f"U dari {s.sumber_U}")
        if s.A_hulu_psu > 0:
            catat("N6", "Banda->Sawu", s.A_hilir_psu / s.A_hulu_psu,
                  f"A_hulu={s.A_hulu_psu} psu, A_hilir={s.A_hilir_psu} psu")
        catat("N7", "Banda->Sawu", s.Kz_m2_per_s, s.keterangan)
t = baca(DN / "ekstrem_salinitas.csv")
if t is not None:
    if "sumber" not in t.columns:
        t["sumber"] = "GLORYS"
    for sb in ["GLORYS", "Argo"]:
        s = t[(t.sumber == sb) & (t.kotak == "banda") & (t.musim == "semua") & (t.ekstrem == "S_maks")]
        if len(s):
            ket = "GLORYS12 bulanan" if sb == "GLORYS" else "rata-rata profil Argo (bin 25 m)"
            catat("N8", f"Laut Banda ({sb})", s.salinitas.iloc[0], ket)
            catat("N9", f"Laut Banda ({sb})", s.kedalaman_m.iloc[0], ket)

# ---------------- gabung & nilai status ----------------
h = pd.DataFrame(hasil, columns=["id", "rincian", "nilai_data", "keterangan_data"])
tab = pred.merge(h, on="id", how="left")


def status(r):
    if pd.isna(r.nilai_data):
        return "belum ada data"
    if r.id == "N3":
        return "cocok" if str(r.nilai_data).replace(" ", "") == str(r.prediksi).replace(" ", "") else "berbeda"
    try:
        x = float(r.nilai_data)
    except ValueError:
        return "?"
    p, mn, mx = (float(r[k]) if pd.notna(r[k]) and str(r[k]) != "" else np.nan
                 for k in ("prediksi", "min", "maks"))
    if np.isfinite(mn) or np.isfinite(mx):
        mn = mn if np.isfinite(mn) else -np.inf
        mx = mx if not np.isnan(mx) else np.inf
        return "dalam rentang prediksi" if mn <= x <= mx else "DI LUAR rentang prediksi"
    if np.isfinite(p) and p != 0:   # prediksi tanpa rentang: laporkan selisih relatif
        return f"tanpa rentang; selisih {100 * (x - p) / abs(p):+.0f}%"
    return "sama" if np.isclose(x, p) else "berbeda"


def selisih(r):
    try:
        x, p = float(r.nilai_data), float(r.prediksi)
    except (TypeError, ValueError):
        return np.nan
    if not (np.isfinite(x) and np.isfinite(p)):
        return np.nan
    if r.id in ("N7",) and x > 0 and p > 0:
        return np.log10(x / p)   # untuk Kz: selisih orde besaran
    return x - p


tab["status"] = tab.apply(status, axis=1)
tab["selisih_data_minus_prediksi"] = tab.apply(selisih, axis=1)
tab.loc[tab.id == "N7", "keterangan_data"] = (tab.loc[tab.id == "N7", "keterangan_data"].fillna("")
                                              + " | selisih = log10(data/prediksi)")
tab["penjelasan"] = tab.id.map(lambda i: penjelasan.get(i, "") or "")


def rapikan(x):
    try:
        return float(f"{float(x):.4g}")
    except (TypeError, ValueError):
        return x


tab["nilai_data"] = tab["nilai_data"].map(rapikan)
kol = ["id", "pemilik", "besaran", "rincian", "prediksi", "min", "maks", "satuan", "nilai_data",
       "selisih_data_minus_prediksi", "status", "keterangan_data", "rumus", "sumber",
       "dibandingkan_dengan", "penjelasan"]
tab = tab[kol]
tab.to_csv(OUT / "tabel_prediksi_vs_data.csv", index=False, float_format="%.4g")


def fmt(x):
    try:
        x = float(x)
        return "—" if np.isnan(x) else ("∞" if np.isinf(x) else f"{x:.3g}")
    except (TypeError, ValueError):
        return "—" if x in (None, "") else str(x)


md = ["# Prediksi H3 vs data — dibuat otomatis oleh scripts/prediksi/02\n",
      "| ID | Besaran | Rincian | Prediksi (rentang) | Data | Selisih | Status |", "|---|---|---|---|---|---|---|"]
for r in tab.itertuples():
    md.append(f"| {r.id} | {r.besaran} | {fmt(r.rincian)} | {fmt(r.prediksi)} ({fmt(r.min)}–{fmt(r.maks)}) "
              f"{r.satuan} | {fmt(r.nilai_data)} | {fmt(r.selisih_data_minus_prediksi)} | {r.status} |")
(OUT / "tabel_prediksi_vs_data.md").write_text("\n".join(md), encoding="utf-8")
print(tab[["id", "rincian", "prediksi", "min", "maks", "nilai_data", "status"]].to_string(index=False))

# ---------------- gambar: posisi data dalam rentang prediksi ----------------
num = tab.copy()
for k in ["prediksi", "min", "maks", "nilai_data"]:
    num[k] = pd.to_numeric(num[k], errors="coerce")
num = num.dropna(subset=["nilai_data", "min", "maks"])
num = num[np.isfinite(num["min"]) & np.isfinite(num["maks"])]
if len(num):
    logs = num.id.isin(["N6", "N7"])
    z = []
    for r, lg in zip(num.itertuples(), logs):
        mn, mx, x = r.min, r.maks, r.nilai_data
        if lg:
            mn, mx, x = (np.log10(max(v_, 1e-12)) for v_ in (mn, mx, x))
        z.append((x - mn) / (mx - mn) if mx > mn else np.nan)
    num["posisi"] = z
    fig, ax = plt.subplots(figsize=(9, 0.35 * len(num) + 1.5))
    y = np.arange(len(num))
    ax.axvspan(0, 1, color="tab:green", alpha=0.15, label="rentang prediksi")
    ax.scatter(np.clip(num.posisi, -1, 2), y, color=np.where((num.posisi >= 0) & (num.posisi <= 1),
                                                              "tab:green", "tab:red"), zorder=3)
    ax.set_yticks(y, [f"{r.id} {r.rincian}" for r in num.itertuples()], fontsize=7)
    ax.set_xlim(-1.1, 2.1)
    ax.set_xlabel("Posisi nilai data relatif rentang prediksi (0 = batas bawah, 1 = batas atas; "
                  "N6/N7 skala log)")
    ax.invert_yaxis()
    ax.grid(axis="x", alpha=0.3)
    ax.legend(loc="lower right", fontsize=8)
    ax.set_title("Prediksi H3 vs data (hijau = dalam rentang, merah = di luar)")
    k19.simpan_fig(fig, FIG / "01_prediksi_vs_data.png", "Prediksi terkunci H3 vs data olahan Kelompok 19")
print("\nSelesai. Tabel untuk dashboard: data/derived/prediksi/tabel_prediksi_vs_data.csv")
print("Isi kolom penjelasan di: data/derived/prediksi/penjelasan.yaml lalu jalankan ulang script ini.")
