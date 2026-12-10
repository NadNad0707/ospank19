"""
MOKE 01 - Unduh SST OSTIA harian (Copernicus Marine), 2005-2024.
Produk reprocessed dipakai selama tersedia, sisanya diambil dari
near-real-time (disambung otomatis, dicatat di metadata).
Hasil: data/raw/ostia/ostia_<tahun>_<my|nrt>.nc
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import k19  # noqa: E402

c = k19.cfg()
k19.judul("MOKE 01 - Unduh SST OSTIA")
d = c["dataset"]["ostia"]
k19.unduh_cmems("ostia", "moke", d["kandidat"], d["variabel"], c["domain"]["satelit"],
                c["periode"]["mulai"], c["periode"]["selesai"], k19.RAW / "ostia")
print("\nSelesai. File ada di data/raw/ostia/")
