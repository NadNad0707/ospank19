"""
MOKE 04 - Unduh indeks DMI (IOD) dari NOAA PSL dan ONI (ENSO) dari NOAA CPC,
lalu klasifikasikan tiap tahun: IOD+ / IOD- / netral (rata-rata DMI Sep-Nov,
ambang +-0,4 derajat C) dan El Nino / La Nina / netral (ONI SON, ambang 0,5).

Hasil:
  data/raw/indeks/dmi.had.long.data, oni.ascii.txt   (mentah)
  data/derived/moke/dmi_bulanan.csv
  data/derived/moke/iod_years.csv   <- BAGIKAN KE RAZA supaya definisinya sama

Jika unduhan gagal: buka URL di config.yaml lewat browser, simpan file
dengan nama yang sama ke folder data/raw/indeks/, lalu jalankan ulang.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import k19  # noqa: E402

c = k19.cfg()
k19.judul("MOKE 04 - Indeks iklim DMI & ONI")
folder = k19.RAW / "indeks"
k19.pastikan(folder, k19.DERIVED / "moke")


def unduh(url, path):
    if path.exists() and path.stat().st_size > 500:
        print(f"   {path.name} sudah ada")
        return True
    try:
        r = requests.get(url, timeout=120)
        r.raise_for_status()
        path.write_bytes(r.content)
        k19.catat_metadata("moke", nama=path.stem, sumber=url, produk_atau_dataset_id=path.name,
                           variabel="indeks", file=path.name)
        print(f"   {path.name} terunduh")
        return True
    except Exception as e:
        print(f"   [!] gagal mengunduh {url}: {e}")
        return False


f_dmi = folder / "dmi.had.long.data"
f_oni = folder / "oni.ascii.txt"
if not unduh(c["indeks_url"]["dmi"], f_dmi):
    sys.exit("DMI wajib ada. Unduh manual (lihat keterangan di atas script) lalu ulangi.")
ada_oni = unduh(c["indeks_url"]["oni"], f_oni)

# --- baca DMI format PSL: baris "tahun + 12 nilai", -9999 = kosong ---
baris = []
for ln in f_dmi.read_text().splitlines():
    p = ln.split()
    if len(p) == 13:
        try:
            th = int(p[0])
            nilai = [float(v) for v in p[1:]]
        except ValueError:
            continue
        if 1800 < th < 2200:
            for b, v in enumerate(nilai, 1):
                baris.append((th, b, np.nan if v < -99 else v))
dmi = pd.DataFrame(baris, columns=["tahun", "bulan", "dmi"])
dmi.to_csv(k19.DERIVED / "moke" / "dmi_bulanan.csv", index=False)
print(f"   DMI: {dmi.tahun.min()}-{dmi.tahun.max()}")

# --- ONI (kolom: SEAS YR TOTAL ANOM) ---
oni_son = {}
if ada_oni:
    for ln in f_oni.read_text().splitlines()[1:]:
        p = ln.split()
        if len(p) == 4 and p[0] == "SON":
            oni_son[int(p[1])] = float(p[3])

bk = c["iod"]["bulan_klasifikasi"]
amb = c["iod"]["ambang"]
mulai = int(c["periode"]["mulai"][:4])
selesai = int(c["periode"]["selesai"][:4])
hasil = []
for th in range(mulai, selesai + 1):
    v = dmi[(dmi.tahun == th) & dmi.bulan.isin(bk)].dmi.mean()
    kelas = "IOD+" if v >= amb else ("IOD-" if v <= -amb else "netral")
    o = oni_son.get(th, np.nan)
    enso = ("" if np.isnan(o) else
            "El Nino" if o >= c["enso"]["ambang"] else
            "La Nina" if o <= -c["enso"]["ambang"] else "netral")
    hasil.append(dict(tahun=th, dmi_son=round(v, 3), kelas_iod=kelas,
                      oni_son=o, kelas_enso=enso))
iod = pd.DataFrame(hasil)
iod.to_csv(k19.DERIVED / "moke" / "iod_years.csv", index=False)
print("\nKlasifikasi tahun (DMI rata-rata bulan", bk, ", ambang", amb, "C):")
print(iod.to_string(index=False))
print("\nFile: data/derived/moke/iod_years.csv  -> kirim juga ke Raza")
