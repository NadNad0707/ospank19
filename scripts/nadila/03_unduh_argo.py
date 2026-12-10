"""
NADILA 03 - Unduh profil Argo (mode 'standard' = data ber-QC baik) lewat argopy,
per tahun dan per wilayah di config.yaml. Sumber ERDDAP Ifremer; jika gagal
dicoba sumber GDAC.
Hasil: data/raw/argo/argo_w<wilayah>_<tahun>.csv  (kosong = tidak ada profil)

WOD (opsional, manual): jika kalian mengunduh profil World Ocean Database,
simpan sebagai CSV di data/raw/wod/ dengan kolom:
    lon, lat, time, depth, temp, sal
(temp = suhu in situ C, sal = salinitas praktis). Script 05 akan ikut membacanya.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import k19  # noqa: E402

try:
    import argopy
    from argopy import DataFetcher
except ImportError:
    sys.exit("argopy belum terpasang. Jalankan install_env.bat dulu.")

c = k19.cfg()
folder = k19.RAW / "argo"
k19.pastikan(folder, k19.RAW / "wod")
try:
    argopy.set_options(api_timeout=600)
except Exception:
    pass
pmaks = c["domain"]["argo_tekanan_maks"]
th0, th1 = int(c["periode"]["mulai"][:4]), int(c["periode"]["selesai"][:4])
KOLOM = ["LONGITUDE", "LATITUDE", "TIME", "PRES", "TEMP", "PSAL", "PLATFORM_NUMBER", "CYCLE_NUMBER"]

k19.judul("NADILA 03 - Unduh Argo")
for iw, (x0, x1, y0, y1) in enumerate(c["domain"]["argo_wilayah"]):
    for th in range(th0, th1 + 1):
        out = folder / f"argo_w{iw}_{th}.csv"
        if out.exists():
            print(f"   {out.name} sudah ada")
            continue
        kotak = [x0, x1, y0, y1, 0, pmaks, f"{th}-01-01", f"{th + 1}-01-01"]
        df, err = None, ""
        for src in ["erddap", "gdac"]:
            try:
                ds = DataFetcher(src=src, mode="standard").region(kotak).to_xarray()
                d = ds.to_dataframe().reset_index()
                df = d[[k for k in KOLOM if k in d.columns]]
                break
            except Exception as e:
                err = str(e).splitlines()[0][:150] if str(e) else type(e).__name__
                if "not found" in err.lower() or "DataNotFound" in type(e).__name__:
                    df = pd.DataFrame(columns=KOLOM)
                    break
        if df is None:
            print(f"   [!] {out.name}: gagal ({err}). Jalankan ulang nanti.")
            continue
        df.to_csv(out, index=False)
        n_prof = df.groupby(["PLATFORM_NUMBER", "CYCLE_NUMBER"]).ngroups if len(df) else 0
        print(f"   {out.name}: {n_prof} profil, {len(df)} titik", flush=True)
        k19.catat_metadata("nadila", nama="argo", sumber=f"Argo via argopy ({src})",
                           produk_atau_dataset_id="Argo GDAC, mode standard",
                           versi=argopy.__version__, variabel="TEMP PSAL PRES",
                           bujur_min=x0, bujur_maks=x1, lintang_min=y0, lintang_maks=y1,
                           kedalaman=f"0-{pmaks} dbar", mulai=f"{th}-01-01",
                           selesai=f"{th}-12-31", file=out.name)
print("\nSelesai. File ada di data/raw/argo/")
