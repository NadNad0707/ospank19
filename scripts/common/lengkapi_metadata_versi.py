"""
Lengkapi kolom 'versi' dan 'produk' di data/metadata/metadata_*.csv untuk dataset
Copernicus Marine yang versinya belum tercatat (syarat metadata tugas: produk/ID,
versi, domain, periode, tanggal unduh).

Versi diambil dari katalog resmi Copernicus Marine (copernicusmarine.describe):
label versi terbaru dari dataset_id yang dipakai (mis. GLORYS '202311'), plus
product_id dan DOI produk. Perlu internet; tidak perlu login.

Pemakaian:  python scripts/common/lengkapi_metadata_versi.py
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import k19  # noqa: E402

try:
    import copernicusmarine as cm
except ImportError:
    sys.exit("copernicusmarine belum terpasang (jalankan install_env.bat).")

k19.judul("Lengkapi versi dataset di metadata")
cache = {}


def info(did):
    if did in cache:
        return cache[did]
    hasil = None
    try:
        cat = cm.describe(dataset_id=did, disable_progress_bar=True)
        for p in cat.products:
            for d in p.datasets:
                if d.dataset_id == did:
                    labels = sorted(v.label for v in d.versions if v.label)
                    hasil = dict(versi=labels[-1] if labels else "",
                                 product_id=p.product_id,
                                 doi=p.digital_object_identifier or "")
    except Exception as e:  # noqa
        print(f"   [!] {did}: {str(e).splitlines()[0][:150]}")
    cache[did] = hasil
    return hasil


for f in sorted(k19.META.glob("metadata_*.csv")):
    m = pd.read_csv(f, dtype=str).fillna("")
    if "product_id" not in m.columns:
        m["product_id"] = ""
    if "doi_produk" not in m.columns:
        m["doi_produk"] = ""
    ubah = 0
    for i, r in m.iterrows():
        if "Copernicus" not in r.sumber:
            continue
        inf = info(r.produk_atau_dataset_id)
        if not inf:
            continue
        versi_lama = r.versi.strip()
        if inf["versi"] and inf["versi"] not in versi_lama:
            m.at[i, "versi"] = (f"{inf['versi']} (product_version {versi_lama})"
                                if versi_lama and versi_lama.lower() != "nan" else inf["versi"])
            ubah += 1
        m.at[i, "product_id"] = inf["product_id"]
        m.at[i, "doi_produk"] = inf["doi"]
    m.to_csv(f, index=False)
    print(f"   {f.name}: {ubah} baris diperbarui")
    print(m.groupby("produk_atau_dataset_id")[["product_id", "versi", "doi_produk"]].first().to_string())
print("\nSelesai.")
