"""
NADILA 01 - Unduh GLORYS12 BULANAN (T, S, u, v; 0-2000 m), 2005-2024:
  a) kotak utama Laut Banda - Laut Sawu (hulu & hilir)
  b) kotak kecil pintu masuk Pasifik (pembanding T-S)
Seri reanalisis 'my' disambung otomatis dengan 'myint' (interim) untuk
tahun-tahun terakhir; titik sambung tercatat di data/metadata/metadata_nadila.csv.
Hasil: data/raw/glorys/glorys_utama_<tahun>_<my|myint>.nc, glorys_pasifik_...
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import k19  # noqa: E402

c = k19.cfg()
d = c["dataset"]["glorys_bulanan"]
dmaks = c["domain"]["glorys_kedalaman_maks"]
for nama in ["glorys_utama", "glorys_pasifik"]:
    k19.judul(f"NADILA 01 - Unduh {nama} (bulanan)")
    k19.unduh_cmems(nama, "nadila", d["kandidat"], d["variabel"], c["domain"][nama],
                    c["periode"]["mulai"], c["periode"]["selesai"], k19.RAW / "glorys",
                    kedalaman=[0, dmaks])
print("\nSelesai. File ada di data/raw/glorys/")
