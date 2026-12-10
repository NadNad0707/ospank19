"""
MOKE 02 - Unduh klorofil-a CMEMS Ocean Colour L4 gap-free harian 4 km, 2005-2024.
Hasil: data/raw/klorofil/klorofil_<tahun>_<my|myint|nrt>.nc
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import k19  # noqa: E402

c = k19.cfg()
k19.judul("MOKE 02 - Unduh klorofil-a")
d = c["dataset"]["klorofil"]
k19.unduh_cmems("klorofil", "moke", d["kandidat"], d["variabel"], c["domain"]["satelit"],
                c["periode"]["mulai"], c["periode"]["selesai"], k19.RAW / "klorofil")
print("\nSelesai. File ada di data/raw/klorofil/")
