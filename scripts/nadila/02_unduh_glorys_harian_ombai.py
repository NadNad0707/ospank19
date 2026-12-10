"""
NADILA 02 - Unduh GLORYS12 HARIAN hanya pada irisan tipis penampang Selat Ombai
(garis bujur di config.yaml, semua kedalaman), 2005-2024.
Hanya irisan agar ukurannya kecil (3D harian seluruh kotak bisa puluhan GB).
Hasil: data/raw/glorys_ombai/ombai_<tahun>_<my|myint>.nc
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import k19  # noqa: E402

c = k19.cfg()
o = c["ombai"]
d = c["dataset"]["glorys_harian"]
batas = [o["bujur"] - 0.06, o["bujur"] + 0.06, o["lintang_min"], o["lintang_maks"]]
k19.judul("NADILA 02 - Unduh GLORYS harian penampang Ombai")
k19.unduh_cmems("ombai", "nadila", d["kandidat"], d["variabel"], batas,
                c["periode"]["mulai"], c["periode"]["selesai"], k19.RAW / "glorys_ombai",
                kedalaman=[0, o["kedalaman_maks"]])
print("\nSelesai. File ada di data/raw/glorys_ombai/")
