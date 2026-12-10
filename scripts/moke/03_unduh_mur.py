"""
MOKE 03 - Unduh SST MUR (0,01 derajat, harian) lewat ERDDAP NOAA CoastWatch.
Tanpa akun. Diunduh per bulan supaya ringan dan bisa dilanjutkan.
Hasil: data/raw/mur/mur_<tahun>_<bulan>.nc
"""
import sys
import time
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import k19  # noqa: E402

c = k19.cfg()
k19.judul("MOKE 03 - Unduh SST MUR (ERDDAP)")
x0, x1, y0, y1 = c["domain"]["mur"]
dsid = c["mur_erddap"]["dataset_id"]
folder = k19.RAW / "mur"
gagal = []
k19.pastikan(folder)

bulan = pd.period_range(c["domain"]["mur_mulai"], c["domain"]["mur_selesai"], freq="M")
for i, p in enumerate(bulan, 1):
    out = folder / f"mur_{p.year}_{p.month:02d}.nc"
    print(f"[{i}/{len(bulan)}] {out.name}", flush=True)
    if k19.file_valid(out):
        print("   sudah ada, dilewati")
        continue
    t0 = p.start_time.strftime("%Y-%m-%dT09:00:00Z")
    t1 = p.end_time.strftime("%Y-%m-%dT09:00:00Z")
    kueri = (f"{dsid}.nc?analysed_sst[({t0}):1:({t1})]"
             f"[({y0}):1:({y1})][({x0}):1:({x1})]")
    berhasil = False
    for coba in range(1, 4):
        for server in c["mur_erddap"]["server"]:
            url = f"{server}/griddap/{kueri}"
            try:
                with requests.get(url, stream=True, timeout=600) as r:
                    r.raise_for_status()
                    tmp = out.with_suffix(".part")
                    with open(tmp, "wb") as f:
                        for blok in r.iter_content(1 << 20):
                            f.write(blok)
                tmp.replace(out)
                if k19.file_valid(out):
                    berhasil = True
                    k19.catat_metadata("moke", nama="mur", sumber=f"NASA JPL MUR via ERDDAP {server}",
                                       produk_atau_dataset_id=dsid, versi="4.1",
                                       variabel="analysed_sst", bujur_min=x0, bujur_maks=x1,
                                       lintang_min=y0, lintang_maks=y1, mulai=p.start_time.date(),
                                       selesai=p.end_time.date(), file=out.name)
                    break
            except Exception as e:
                print(f"   gagal di {server} (percobaan {coba}): {str(e)[:150]}")
        if berhasil:
            break
        time.sleep(15 * coba)
    if not berhasil:
        print("   >> dilewati. Jalankan ulang script ini nanti untuk melanjutkan.")
        gagal.append(out.name)
k19.laporan_gagal("mur", gagal)
print("\nSelesai. File ada di data/raw/mur/")
