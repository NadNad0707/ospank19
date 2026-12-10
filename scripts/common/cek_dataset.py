"""
Cek login Copernicus Marine dan ketersediaan dataset (tanpa mengunduh).
Pemakaian:  python scripts/common/cek_dataset.py moke
            python scripts/common/cek_dataset.py nadila
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import k19  # noqa: E402

siapa = sys.argv[1] if len(sys.argv) > 1 else "semua"
c = k19.cfg()
grup = {"moke": ["ostia", "klorofil"],
        "nadila": ["glorys_bulanan", "glorys_harian"]}
daftar = grup.get(siapa, grup["moke"] + grup["nadila"])

k19.judul("Cek dataset Copernicus Marine")
ok_total = True
for nama in daftar:
    isi = c["dataset"][nama]
    var = isi["variabel"][0] if isinstance(isi["variabel"], list) else isi["variabel"]
    batas = c["domain"]["glorys_utama"] if "glorys" in nama else c["domain"]["satelit"]
    print(f"\n{nama}:")
    ada = 0
    for did in isi["kandidat"]:
        r = k19.cakupan_waktu(did, var, batas)
        if r:
            ada += 1
            print(f"   OK  {did}\n       cakupan {r[0].date()} s/d {r[1].date()}  versi '{r[2]}'")
    if ada == 0:
        ok_total = False
        print("   [X] tidak ada kandidat yang bisa dibuka")

print()
if ok_total:
    print("SEMUA OK. Lanjutkan ke langkah unduh.")
else:
    print("ADA MASALAH. Kemungkinan: belum login (jalankan login_copernicus.bat),\n"
          "salah username/password, atau ID dataset berubah. Kirim tampilan layar ini ke Claude.")
    sys.exit(1)
