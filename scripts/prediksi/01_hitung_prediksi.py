"""
PREDIKSI 01 - Hitung prediksi kuantitatif B1 (proposal H3) dari teori + literatur,
lalu KUNCI hasilnya.

Masukan : prediksi/masukan_prediksi.yaml (angka literatur + sumber)
Keluaran: prediksi/prediksi_terkunci.csv   (tabel prediksi, dibaca script 02)
          prediksi/PREDIKSI_H3.md          (penjelasan untuk proposal H3)
          prediksi/kunci.txt               (tanggal kunci + sidik SHA-256 masukan)

Pemakaian:
  python scripts/prediksi/01_hitung_prediksi.py          -> jika sudah terkunci: hanya
                                                            menghitung ulang & mengecek sama
  python scripts/prediksi/01_hitung_prediksi.py --ulang  -> kunci ulang (REVISI; catat alasannya!)
"""
import datetime as dt
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import k19  # noqa: E402

P = k19.ROOT / "prediksi"
f_in = P / "masukan_prediksi.yaml"
teks = f_in.read_bytes()
sidik = hashlib.sha256(teks).hexdigest()
M = yaml.safe_load(teks.decode("utf-8"))
m = {k: v for k, v in M["masukan"].items()}
K = M["konstanta"]
cfg = k19.cfg()


def v(k, kunci="nilai"):
    return m[k].get(kunci, m[k]["nilai"])


def src(*ks):
    out = []
    for k in ks:
        s = m[k]["sumber"]
        out += s if isinstance(s, list) else [s]
    return ", ".join(dict.fromkeys(out))


rows = []


def tambah(id_, pemilik, besaran, rumus, nilai, mn, mx, satuan, sumber, dibanding, konsep):
    rows.append(dict(id=id_, pemilik=pemilik, besaran=besaran, rumus=rumus,
                     prediksi=nilai, min=mn, maks=mx, satuan=satuan, sumber=sumber,
                     dibandingkan_dengan=dibanding, konsep=konsep))


# ---------------------------------------------------------------- MOKE
f = 2 * K["omega"] * np.sin(np.deg2rad(v("lintang_pantai_selatan")))
c, cmin, cmax = v("c1_baroklinik"), v("c1_baroklinik", "min"), v("c1_baroklinik", "maks")
R, Rmin, Rmax = c / f / 1e3, cmin / f / 1e3, cmax / f / 1e3
tau, tmin, tmax = (v("tegangan_angin_juli", k) for k in ("nilai", "min", "maks"))
rho = K["rho_air_laut"]
Me, Memin, Memax = tau / (rho * f), tmin / (rho * f), tmax / (rho * f)
w = Me / (R * 1e3) * 86400
wmin, wmax = Memin / (Rmax * 1e3) * 86400, Memax / (Rmin * 1e3) * 86400

b, bmin, bmax = (v("bulan_puncak_upwelling", k) for k in ("nilai", "min", "maks"))
tambah("M1", "Moke", "Bulan SST minimum di kotak pantai selatan", "teori Ekman + waktu monsun tenggara",
       b, bmin, bmax, "bulan", src("bulan_puncak_upwelling"),
       "tabel_puncak_musiman.csv: bulan_sst_min (kotak pantai)",
       "Angin tenggara JJA -> transpor Ekman menjauhi pantai (BBS: ke kiri angin) -> upwelling; puncak akhir musim timur.")
tambah("M2", "Moke", "Bulan klorofil maksimum di kotak pantai selatan", "respons biologis upwelling",
       b, bmin, bmax, "bulan", src("bulan_puncak_upwelling"),
       "tabel_puncak_musiman.csv: bulan_chl_maks (kotak pantai)",
       "Nutrien yang terangkat upwelling memicu fitoplankton; klorofil memuncak bersamaan/sesudah SST minimum.")
s, smin, smax = (v("sst_agustus_pantai", k) for k in ("nilai", "min", "maks"))
tambah("M3", "Moke", "SST klimatologi minimum di kotak pantai", "literatur (satelit 2007-2020)",
       s, smin, smax, "degC", src("sst_agustus_pantai"),
       "tabel_puncak_musiman.csv: sst_min_C (kotak pantai)",
       "Besar pendinginan upwelling musiman.")
ch, chmin, chmax, c0 = v("chl_puncak_agustus"), v("chl_puncak_agustus", "min"), \
    v("chl_puncak_agustus", "maks"), v("chl_minimum_februari")
tambah("M4", "Moke", "Rasio klorofil maksimum/minimum musiman di kotak pantai",
       "chl_Agu / chl_Feb", ch / c0, chmin / c0, chmax / c0, "kali", src("chl_puncak_agustus"),
       "tabel_puncak_musiman.csv: rasio_chl_maks_min (kotak pantai)",
       "Kontras kesuburan musim timur vs musim barat.")
tambah("M5", "Moke", "Lebar zona dingin upwelling (≈ radius deformasi R)",
       "R = c1/|f|, f = 2Ω sin φ", R, Rmin, Rmax, "km", src("c1_baroklinik", "lintang_pantai_selatan"),
       "lebar e-folding pendinginan dari pantai (dihitung script 02 dari ostia_klimatologi.nc, Agustus)",
       "Upwelling pantai terperangkap dalam jarak orde R dari pantai; di luar itu rotasi menahan respons.")
tambah("M6", "Moke+Raza", "Transpor Ekman lepas pantai (Juli)", "M = τ/(ρ|f|)", Me, Memin, Memax, "m2/s",
       src("tegangan_angin_juli"), "MANUAL: hasil transpor Ekman Raza (isi prediksi/data_manual.yaml)",
       "Volume air per meter garis pantai yang didorong menjauhi pantai.")
tambah("M7", "Moke+Raza", "Kecepatan upwelling pantai", "w = M / R", w, wmin, wmax, "m/hari",
       src("tegangan_angin_juli", "c1_baroklinik"), "MANUAL: w dari hasil Raza (M) / lebar zona dingin",
       "Kontinuitas: air yang pergi lepas pantai diganti dari bawah dalam pita selebar R.")
a, amin, amax = (v("amplitudo_msf_sst", k) for k in ("nilai", "min", "maks"))
tambah("M8", "Moke", "Amplitudo SST siklus purnama-perbani (14,77 hari) di kotak selat",
       "literatur satelit", a, amin, amax, "degC", src("amplitudo_msf_sst"),
       "tabel_purnama_perbani.csv: amplitudo_MSf_C (kotak selat, MUR; cadangan OSTIA)",
       "Mixing ∝ U³: purnama mengaduk lebih kuat -> SST selat lebih dingin; laut terbuka/pantai tanpa sinyal kuat.")
j = v("jeda_arus_puncak") + v("jeda_respons_mixing")
jmin = v("jeda_arus_puncak") + v("jeda_respons_mixing", "min")
jmax = v("jeda_arus_puncak") + v("jeda_respons_mixing", "maks")
tambah("M9", "Moke", "Hari SST terdingin setelah bulan baru/purnama di selat",
       "jeda arus puncak + jeda respons mixing", j, jmin, jmax, "hari",
       src("jeda_arus_puncak", "jeda_respons_mixing"),
       "tabel_purnama_perbani.csv: hari_terdingin_relatif_purnama (kotak selat)",
       "Arus pasut paling kuat ~2,7 hari setelah syzygy (umur pasut), lalu SST perlu waktu untuk merespons.")
M2a, S2a = v("amplitudo_arus_M2"), v("amplitudo_arus_S2")
rU = (M2a + S2a) / (M2a - S2a)
tambah("M10", "Moke+Azka", "Rasio U³ purnama/perbani (dan geseran log10 h/U³ front)",
       "[(M2+S2)/(M2−S2)]³ ; Δlog10(h/U³) = 3 log10[(M2+S2)/(M2−S2)]", rU ** 3, np.nan, np.nan, "kali",
       src("amplitudo_arus_M2", "amplitudo_arus_S2"),
       f"MANUAL: rasio dari arus pasut model Azka (TPXO/FES). Geseran front prediksi = {3 * np.log10(rU):.2f} satuan log10",
       "Siklus purnama-perbani mengubah energi pengadukan ~puluhan kali -> posisi front h/U³ bergeser.")
an, anmin, anmax = (v("anomali_sst_iodpos", k) for k in ("nilai", "min", "maks"))
tambah("M11", "Moke", "Anomali SST tahun IOD+ di kotak pantai (JJA & SON)", "literatur kasus 2015, dilemahkan untuk komposit",
       an, anmin, anmax, "degC", src("anomali_sst_iodpos"),
       "tabel_komposit_iod_kotak.csv: anom_IODpos, variabel sst (kotak pantai)",
       "IOD+ memperkuat angin tenggara & mendangkalkan termoklin -> upwelling lebih kuat -> SST lebih dingin.")
d_chl = v("anomali_chl_iodpos")
la = np.log10((ch + d_chl) / ch)
la_min = np.log10((ch + v("anomali_chl_iodpos", "min")) / ch)
la_max = np.log10((chmin + v("anomali_chl_iodpos", "maks")) / chmin)
tambah("M12", "Moke", "Anomali log10 klorofil tahun IOD+ di kotak pantai (JJA & SON)",
       "log10((chl_klim + Δchl)/chl_klim)", la, la_min, la_max, "log10", src("anomali_chl_iodpos", "chl_puncak_agustus"),
       "tabel_komposit_iod_kotak.csv: anom_IODpos, variabel chl (kotak pantai)",
       "Upwelling lebih kuat -> nutrien lebih banyak -> klorofil lebih tinggi (anomali positif).")
tambah("M13", "Moke", "Rasio amplitudo purnama-perbani JJA / DJF di selat", "literatur (kualitatif: > 1)",
       np.nan, 1.0, np.inf, "kali", "susanto2022, ray2019",
       "tabel_purnama_perbani.csv: amplitudo JJA dibagi DJF (kotak selat)",
       "Musim timur: stratifikasi di selat keluar Arlindo lebih kuat & termoklin dangkal -> jejak mixing lebih besar.")

# ---------------------------------------------------------------- NADILA
T, Tmin, Tmax = (v("transpor_ombai", k) for k in ("nilai", "min", "maks"))
tambah("N1", "Nadila", "Transpor rata-rata Selat Ombai (ke barat positif)", "observasi INSTANT",
       T, Tmin, Tmax, "Sv", src("transpor_ombai"),
       "transpor_ombai_statistik.csv: total_Sv rata2_Sv",
       "Arlindo keluar ke Samudra Hindia; Ombai salah satu dari tiga pintu keluar utama.")
tambah("N2", "Nadila", "Bulan transpor Ombai maksimum", "observasi INSTANT (siklus musiman)",
       v("bulan_transpor_maks"), np.nan, np.nan, "bulan", src("bulan_transpor_maks"),
       "transpor_ombai_klimatologi.csv: bulan dengan total_Sv_mean terbesar",
       "Variasi musiman monsun dan gelombang Kelvin dari Samudra Hindia.")
tambah("N3", "Nadila", "Bulan-bulan transpor Ombai minimum (dua minimum)", "observasi INSTANT",
       "4 & 10", np.nan, np.nan, "bulan", src("bulan_transpor_min"),
       "transpor_ombai_klimatologi.csv: minimum lokal Jan-Jun dan Jul-Des",
       "Minimum pada masa peralihan monsun (gelombang Kelvin semi-tahunan).")
W, H = v("lebar_ombai"), v("kedalaman_efektif_aliran")
U, Umin, Umax = T * 1e6 / (W * H), Tmin * 1e6 / (W * H), Tmax * 1e6 / (W * H)
tambah("N4", "Nadila", "Kecepatan rata-rata aliran di Selat Ombai", "U = T / (lebar × kedalaman efektif)",
       U, Umin, Umax, "m/s", src("transpor_ombai", "lebar_ombai", "kedalaman_efektif_aliran"),
       "transpor_ombai_statistik.csv: kecepatan_rata2_m_per_s (total)",
       "Kecepatan rata-rata penampang; menentukan waktu tempuh massa air.")
L = k19.jarak_km(cfg["kz"]["jalur_banda_sawu"]) * 1e3
tau_d, tau_dmin, tau_dmax = L / U / 86400, L / Umax / 86400, L / Umin / 86400
tambah("N5", "Nadila", "Waktu tempuh Banda -> Sawu", f"τ = L/U, L = {L / 1e3:.0f} km (jalur config.yaml)",
       tau_d, tau_dmin, tau_dmax, "hari", src("transpor_ombai", "lebar_ombai", "kedalaman_efektif_aliran"),
       "estimasi_kz.csv: tau_hari (banda->sawu, S_maks)",
       "Selama perjalanan ini massa air diaduk; makin lama, makin banyak sifatnya berubah.")
Kz, Kzmin, Kzmax = (v("kz_rerata_indonesia", k) for k in ("nilai", "min", "maks"))
h, hmin, hmax = (v("tebal_punuk_smaks", k) for k in ("nilai", "min", "maks"))
eks = lambda kz, t, hh: np.exp(-kz * np.pi ** 2 * t * 86400 / hh ** 2)  # noqa: E731
rasio = eks(Kz, tau_d, h)
tambah("N6", "Nadila", "Sisa amplitudo salinitas maksimum di Sawu relatif Banda (A_hilir/A_hulu)",
       "A_hilir/A_hulu = exp(−Kz π² τ / h²)", rasio, eks(Kzmax, tau_dmax, hmin), eks(Kzmin, tau_dmin, hmax),
       "fraksi", src("kz_rerata_indonesia", "tebal_punuk_smaks"),
       "estimasi_kz.csv: A_hilir_psu / A_hulu_psu (banda->sawu, S_maks)",
       "Jika < 1 jelas, sifat massa air BERUBAH di jalan -> klaim 'sifat sama' dibantah.")
tambah("N7", "Nadila", "Difusivitas vertikal Kz di jalur Arlindo", "literatur (parameterisasi & INDOMIX)",
       Kz, Kzmin, Kzmax, "m2/s", src("kz_rerata_indonesia"),
       "estimasi_kz.csv: Kz_m2_per_s (banda->sawu, S_maks)",
       "Kz besar (>> 1e-5 laut terbuka) = mixing pasut/internal tide kuat di laut Indonesia.")
tambah("N8", "Nadila", "Salinitas maksimum Laut Banda", "observasi CTD", v("smaks_banda"),
       v("smaks_banda", "min"), v("smaks_banda", "maks"), "psu", src("smaks_banda"),
       "ekstrem_salinitas.csv: salinitas (banda, semua, S_maks)",
       "S-maks Pasifik (>~34,8-35) sudah terkikis saat tiba di Banda.")
tambah("N9", "Nadila", "Kedalaman salinitas maksimum Laut Banda", "observasi CTD",
       v("kedalaman_smaks_banda"), v("kedalaman_smaks_banda", "min"), v("kedalaman_smaks_banda", "maks"),
       "m", src("kedalaman_smaks_banda"),
       "ekstrem_salinitas.csv: kedalaman_m (banda, semua, S_maks)",
       "Inti air subtropis Pasifik di termoklin atas.")

tab = pd.DataFrame(rows)


def bulat(x):
    if isinstance(x, (int, float, np.floating)) and np.isfinite(x):
        return float(f"{x:.4g}")
    return x


for kol in ["prediksi", "min", "maks"]:
    tab[kol] = tab[kol].map(bulat)

f_out = P / "prediksi_terkunci.csv"
f_kunci = P / "kunci.txt"
ulang = "--ulang" in sys.argv
k19.judul("PREDIKSI 01 - Hitung & kunci prediksi")
if f_out.exists() and not ulang:
    lama = pd.read_csv(f_out, dtype=str)
    baru = tab.astype(str)
    sama = lama[["id", "prediksi", "min", "maks"]].equals(baru[["id", "prediksi", "min", "maks"]])
    print(open(f_kunci, encoding="utf-8").read() if f_kunci.exists() else "")
    print("Prediksi sudah TERKUNCI. Hasil hitung ulang", "SAMA dengan versi terkunci." if sama
          else "BERBEDA dari versi terkunci! (masukan berubah?)")
    sys.exit(0)

tab.to_csv(f_out, index=False)
waktu = dt.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z")
f_kunci.write_text(f"Dikunci : {waktu}\nSHA-256 masukan_prediksi.yaml : {sidik}\n"
                   f"{'REVISI (kunci ulang)' if ulang else 'Versi pertama'}\n", encoding="utf-8")

# ---------------------------------------------------------------- dokumen
NB = ["", "Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def fmt(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return str(x)
    if not np.isfinite(x):
        return "—" if np.isnan(x) else "∞"
    return f"{x:.3g}"


md = [f"# Prediksi B1 (proposal H3) — Kelompok 19, bagian Moke & Nadila\n",
      f"Dikunci: **{waktu}** · SHA-256 masukan: `{sidik[:16]}…`\n",
      "Prediksi dihitung dari teori/analisis skala dengan masukan dari literatur, **sebelum** data kelompok diolah. "
      "Data hasil olahan nanti dibandingkan otomatis oleh `scripts/prediksi/02_bandingkan_prediksi.py`.\n",
      "| ID | Besaran | Rumus | Prediksi | Rentang | Satuan | Sumber |", "|---|---|---|---|---|---|---|"]
for r in tab.itertuples():
    md.append(f"| {r.id} | {r.besaran} | {r.rumus} | **{fmt(r.prediksi)}** | {fmt(r.min)} – {fmt(r.maks)} | "
              f"{r.satuan} | {r.sumber} |")
md += ["", "## Penjelasan singkat tiap prediksi", ""]
for r in tab.itertuples():
    md.append(f"- **{r.id} – {r.besaran}.** {r.konsep} *Dibandingkan dengan:* {r.dibandingkan_dengan}.")
md += ["", "## Contoh perhitungan (untuk tanya jawab)", "",
       f"- f di {v('lintang_pantai_selatan')}° LS = 2Ω sin φ = {f:.3e} s⁻¹ (nilai mutlak; di BBS f negatif).",
       f"- R = c₁/|f| = {c} / {f:.3e} = {R:.0f} km (rentang {Rmin:.0f}–{Rmax:.0f} km untuk c₁ {cmin}–{cmax} m/s).",
       f"- M = τ/(ρ|f|) = {tau} / ({rho:.0f} × {f:.3e}) = {Me:.2f} m² s⁻¹.",
       f"- w = M/R = {Me:.2f} / {R * 1e3:.0f} = {Me / (R * 1e3):.2e} m s⁻¹ ≈ {w:.1f} m/hari.",
       f"- Rasio arus purnama/perbani = (M2+S2)/(M2−S2) = ({M2a}+{S2a})/({M2a}−{S2a}) = {rU:.2f}; "
       f"U³ → ×{rU ** 3:.1f}; Δlog10(h/U³) = {3 * np.log10(rU):.2f}.",
       f"- U Ombai = T/(W·H) = {T}×10⁶ / ({W:.0f} × {H:.0f}) = {U:.3f} m/s.",
       f"- τ = L/U = {L / 1e3:.0f} km / {U:.3f} m/s = {tau_d:.0f} hari.",
       f"- A_hilir/A_hulu = exp(−Kz π² τ/h²) = exp(−{Kz:g} × 9,87 × {tau_d * 86400:.2e} / {h}²) = {rasio:.2f}.",
       "", "## Sumber", ""]
dipakai = sorted({s.strip() for x in tab.sumber for s in str(x).split(",")})
for k in dipakai:
    if k in M["sumber"]:
        md.append(f"- **{k}** — {M['sumber'][k]}")
(P / "PREDIKSI_H3.md").write_text("\n".join(md), encoding="utf-8")

with pd.option_context("display.width", 200, "display.max_colwidth", 40):
    print(tab[["id", "besaran", "prediksi", "min", "maks", "satuan"]].to_string(index=False))
print(f"\nTERKUNCI {waktu}. File: prediksi/prediksi_terkunci.csv, prediksi/PREDIKSI_H3.md, prediksi/kunci.txt")
