"""
MOKE 09 - Kumpulkan angka utama ke satu file Markdown untuk Nadia (dashboard)
dan sebagai bahan interpretasi +-1 halaman. Angka diambil dari CSV hasil
script 05-08 (tidak ada angka yang diketik tangan).

Hasil: data/derived/moke/ringkasan_angka_moke.md
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import k19  # noqa: E402

D = k19.DERIVED / "moke"
NB = ["", "Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
k19.judul("MOKE 09 - Ringkasan angka")
bag = ["# Ringkasan angka Moke (SST & klorofil-a) - dibuat otomatis oleh moke/09\n"]


def tabel_md(df):
    try:
        return df.to_markdown(index=False)
    except ImportError:
        return "```\n" + df.to_string(index=False) + "\n```"


f = D / "tabel_puncak_musiman.csv"
if f.exists():
    t = pd.read_csv(f)
    t["bulan_sst_min"] = t.bulan_sst_min.map(lambda b: NB[b])
    t["bulan_chl_maks"] = t.bulan_chl_maks.map(lambda b: NB[b])
    bag += ["## 1. Kapan & di mana paling dingin dan paling subur (klimatologi 2005-2024)\n",
            tabel_md(t[["label", "jenis", "bulan_sst_min", "sst_min_C", "amplitudo_sst_C",
                        "bulan_chl_maks", "chl_maks", "rasio_chl_maks_min",
                        "bulan_sst_di_bawah_rata2_minus_0p5C"]]), ""]
f = D / "iod_years.csv"
if f.exists():
    t = pd.read_csv(f)
    bag += ["## 2. Klasifikasi tahun\n", tabel_md(t), ""]
f = D / "tabel_komposit_iod_kotak.csv"
if f.exists():
    t = pd.read_csv(f)
    bag += ["## 3. Komposit IOD per kotak (sst: °C, chl: anomali log10)\n",
            tabel_md(t.drop(columns=["kotak"])), ""]
f = D / "korelasi_dmi_kotak.csv"
if f.exists():
    bag += ["## 4. Korelasi anomali SON dengan DMI SON\n", tabel_md(pd.read_csv(f)), ""]
f = D / "tabel_purnama_perbani.csv"
if f.exists():
    t = pd.read_csv(f)
    bag += ["## 5. Sinyal purnama-perbani (MSf 14,77 hari)\n",
            "Amplitudo = setengah beda SST antara fase terdingin dan terhangat dalam siklus. "
            "p < 0,05 dan rasio puncak spektrum > ~1,5 menandakan sinyal pasut nyata.\n",
            tabel_md(t.drop(columns=["kotak"])), ""]
f = D / "qc_laporan.csv"
if f.exists():
    t = pd.read_csv(f)
    bag += ["## 6. Ringkasan QC\n",
            tabel_md(t.groupby("produk")[["persen_piksel_laut_kosong", "nilai_di_luar_rentang",
                                          "spike_total_kotak"]].agg(["mean", "sum"]).round(2)
                     .reset_index()), ""]
bag += ["## 7. Interpretasi (DIISI MOKE sendiri, +-1 halaman)\n",
        "- Pola yang terlihat (kapan/di mana dingin & subur):",
        "- Kaitan dengan pertanyaan kasus (kesuburan Laut Sawu, pengaruh IOD):",
        "- Bukti upwelling musiman vs mixing pasut di selat:",
        "- Keterbatasan data (resolusi OSTIA, klorofil gap-free hasil interpolasi, awan, dll.):"]
(D / "ringkasan_angka_moke.md").write_text("\n".join(bag), encoding="utf-8")
print("   simpan data/derived/moke/ringkasan_angka_moke.md")
