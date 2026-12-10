"""
NADILA 07 - Kumpulkan angka utama ke satu file Markdown (untuk Nadia & bahan
interpretasi +-1 halaman). Semua angka dibaca dari CSV hasil script 04-06.
Hasil: data/derived/nadila/ringkasan_angka_nadila.md
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import k19  # noqa: E402

D = k19.DERIVED / "nadila"
k19.judul("NADILA 07 - Ringkasan angka")


def tabel_md(df):
    try:
        return df.to_markdown(index=False)
    except ImportError:
        return "```\n" + df.to_string(index=False) + "\n```"


bag = ["# Ringkasan angka Nadila (GLORYS, Arlindo, massa air) - dibuat otomatis oleh nadila/07\n"]
for judul, nama, ket in [
    ("1. Statistik transpor Selat Ombai", "transpor_ombai_statistik.csv",
     "Positif = ke barat (keluar Laut Banda menuju Laut Sawu)."),
    ("2. Klimatologi bulanan transpor", "transpor_ombai_klimatologi.csv", ""),
    ("3. Transpor menurut fase IOD (anomali)", "transpor_iod.csv", ""),
    ("4. Ekstrem salinitas per kotak", "ekstrem_salinitas.csv", ""),
    ("5. Estimasi Kz", "estimasi_kz.csv",
     "Bandingkan dengan Kz literatur yang kalian kutip langsung dari paper."),
]:
    f = D / nama
    if f.exists():
        t = pd.read_csv(f)
        bag += [f"## {judul}\n", ket, tabel_md(t), ""]
bag += ["## 6. Interpretasi (DIISI NADILA sendiri, +-1 halaman)\n",
        "- Besar & variasi musiman transpor Ombai, dibandingkan literatur:",
        "- Perubahan sifat massa air Pasifik -> Banda -> Sawu (bukti untuk klaim):",
        "- Kz yang diperlukan & artinya (mixing pasut/internal tide kuat?):",
        "- Keterbatasan (GLORYS tidak menyelesaikan internal tide; asumsi model 1-D; sebaran Argo):"]
(D / "ringkasan_angka_nadila.md").write_text("\n".join(bag), encoding="utf-8")
print("   simpan data/derived/nadila/ringkasan_angka_nadila.md")
