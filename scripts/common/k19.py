"""
k19.py - fungsi bersama untuk semua script Kelompok 19.

Isi:
  - membaca config.yaml dan menentukan folder proyek
  - mencatat metadata dataset (syarat reprodusibilitas tugas)
  - unduh Copernicus Marine per tahun, otomatis menyambung dataset
    reprocessed (MY) dan interim/NRT
  - membuka NetCDF dengan nama koordinat seragam (lat, lon, time)
  - rata-rata kotak, musim, fase purnama-perbani, peta sederhana
"""
from __future__ import annotations

import csv
import datetime as dt
import inspect
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr
import yaml

# Supaya karakter Indonesia/simbol tampil di Anaconda Prompt Windows
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[2]          # folder ospan-k19
RAW = ROOT / "data" / "raw"
ANTARA = ROOT / "data" / "antara"                    # data antara (tidak di-commit)
DERIVED = ROOT / "data" / "derived"                  # data turunan (di-commit)
META = ROOT / "data" / "metadata"
FIG = ROOT / "figures"


def cfg() -> dict:
    with open(ROOT / "config.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def judul(teks: str) -> None:
    print("\n" + "=" * 70 + f"\n {teks}\n" + "=" * 70, flush=True)


def pastikan(*folders: Path) -> None:
    for f in folders:
        Path(f).mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------
# Metadata (produk, ID, versi, domain, periode, tanggal unduh)
# ---------------------------------------------------------------------
KOLOM_META = ["nama", "sumber", "produk_atau_dataset_id", "versi", "variabel",
              "bujur_min", "bujur_maks", "lintang_min", "lintang_maks",
              "kedalaman", "mulai", "selesai", "file", "tanggal_unduh"]


def catat_metadata(pemilik: str, **baris) -> None:
    """Tambah 1 baris ke data/metadata/metadata_<pemilik>.csv"""
    pastikan(META)
    path = META / f"metadata_{pemilik}.csv"
    baru = not path.exists()
    baris.setdefault("tanggal_unduh", dt.datetime.now().strftime("%Y-%m-%d %H:%M"))
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=KOLOM_META, extrasaction="ignore")
        if baru:
            w.writeheader()
        w.writerow({k: baris.get(k, "") for k in KOLOM_META})


# ---------------------------------------------------------------------
# Membuka NetCDF dengan nama koordinat seragam
# ---------------------------------------------------------------------
def seragamkan(ds: xr.Dataset) -> xr.Dataset:
    ganti = {}
    for a, b in [("latitude", "lat"), ("longitude", "lon"), ("LATITUDE", "lat"),
                 ("LONGITUDE", "lon"), ("TIME", "time")]:
        if a in ds.dims or a in ds.coords:
            ganti[a] = b
    ds = ds.rename(ganti)
    if "lat" in ds.dims and ds.lat.size > 1 and ds.lat[0] > ds.lat[-1]:
        ds = ds.sortby("lat")
    return ds


def buka(path, **kw) -> xr.Dataset:
    return seragamkan(xr.open_dataset(path, **kw))


def ke_celsius(da: xr.DataArray) -> xr.DataArray:
    """OSTIA dalam Kelvin -> derajat C (dicek dari satuan / nilai)."""
    satuan = str(da.attrs.get("units", "")).lower().strip()
    if satuan in ("k", "kelvin", "degk", "deg_k"):
        kelvin = True
    elif satuan.startswith(("deg", "celsius", "°c", "c")):
        kelvin = False
    else:  # satuan tidak jelas -> lihat nilai
        sampel = da.isel(time=slice(0, 3)) if "time" in da.dims else da
        kelvin = float(sampel.mean(skipna=True)) > 200
    if kelvin:
        da = da - 273.15
    da.attrs["units"] = "degC"
    return da


def potong_kotak(obj, batas):
    x0, x1, y0, y1 = batas
    return obj.sel(lon=slice(x0, x1), lat=slice(y0, y1))


def rata_kotak(da: xr.DataArray, batas) -> xr.DataArray:
    """Rata-rata spasial berbobot cos(lintang) di dalam kotak."""
    sub = potong_kotak(da, batas)
    w = np.cos(np.deg2rad(sub.lat))
    return sub.weighted(w.fillna(0)).mean(("lat", "lon"), skipna=True)


def bulan_ke_musim(bulan, c=None) -> np.ndarray:
    c = c or cfg()
    peta = {}
    for kode, isi in c["musim"].items():
        for b in isi["bulan"]:
            peta[b] = kode
    return np.array([peta[int(b)] for b in np.atleast_1d(bulan)])


# ---------------------------------------------------------------------
# Fase purnama-perbani (siklus MSf ~14,77 hari) dari fase bulan
# ---------------------------------------------------------------------
BULAN_SINODIK = 29.530588853                       # hari
BULAN_BARU_ACUAN = pd.Timestamp("2000-01-06 18:14")  # bulan baru acuan (UTC)


def fase_purnama_perbani(waktu) -> np.ndarray:
    """0 = bulan baru/purnama (pasang purnama, spring), 0,5 = perbani (neap).
    Catatan: respon laut biasanya tertinggal 1-3 hari dari fase astronomis."""
    t = pd.to_datetime(np.asarray(waktu))
    hari = (t - BULAN_BARU_ACUAN) / pd.Timedelta(days=1)
    return np.mod(2.0 * np.asarray(hari) / BULAN_SINODIK, 1.0)


# ---------------------------------------------------------------------
# Jarak lingkaran besar
# ---------------------------------------------------------------------
def jarak_km(titik) -> float:
    R = 6371.0
    total = 0.0
    for (x0, y0), (x1, y1) in zip(titik[:-1], titik[1:]):
        p0, p1 = np.deg2rad(y0), np.deg2rad(y1)
        dl = np.deg2rad(x1 - x0)
        a = np.sin((p1 - p0) / 2) ** 2 + np.cos(p0) * np.cos(p1) * np.sin(dl / 2) ** 2
        total += 2 * R * np.arcsin(np.sqrt(a))
    return total


# ---------------------------------------------------------------------
# Copernicus Marine
# ---------------------------------------------------------------------
def _cm():
    try:
        import copernicusmarine as cm
    except ImportError:
        sys.exit("Paket copernicusmarine belum ada. Jalankan install_env.bat dulu.")
    return cm


def cakupan_waktu(dataset_id: str, variabel: str, batas) -> tuple | None:
    """Buka dataset secara 'malas' (tanpa unduh) untuk membaca rentang waktunya."""
    cm = _cm()
    x0, x1, y0, y1 = batas
    try:
        ds = cm.open_dataset(dataset_id=dataset_id, variables=[variabel],
                             minimum_longitude=x0, maximum_longitude=x0 + 0.3,
                             minimum_latitude=y0, maximum_latitude=y0 + 0.3)
        t = pd.to_datetime(ds["time"].values)
        versi = ds.attrs.get("product_version", ds.attrs.get("version", ""))
        ds.close()
        return t.min().normalize(), t.max().normalize(), str(versi)
    except Exception as e:  # noqa
        print(f"   [!] {dataset_id}: tidak bisa dibuka ({(str(e) or type(e).__name__).splitlines()[0][:150]})")
        return None


def rencana_segmen(kandidat, variabel, batas, mulai, selesai):
    """Untuk tiap tahun, tentukan dataset mana yang dipakai untuk rentang tanggal mana.
    Hasil: list (tahun, dataset_id, tgl_awal, tgl_akhir, versi)."""
    cak = []
    for did in kandidat:
        r = cakupan_waktu(did, variabel, batas)
        if r:
            print(f"   {did}: {r[0].date()} s/d {r[1].date()}")
            cak.append((did, *r))
    if not cak:
        sys.exit("Tidak ada dataset yang bisa dibuka. Cek login (login_copernicus.bat) "
                 "dan koneksi internet, lalu ulangi.")
    mulai, selesai = pd.Timestamp(mulai), pd.Timestamp(selesai)
    segmen = []
    for th in range(mulai.year, selesai.year + 1):
        a = max(pd.Timestamp(f"{th}-01-01"), mulai)
        b = min(pd.Timestamp(f"{th}-12-31"), selesai)
        kursor = a
        for did, t0, t1, ver in cak:
            if kursor > b:
                break
            s0, s1 = max(kursor, t0), min(b, t1)
            if s0 <= s1 and s0 == kursor:
                segmen.append((th, did, s0, s1, ver))
                kursor = s1 + pd.Timedelta(days=1)
        if kursor <= b:
            print(f"   [!] {kursor.date()} s/d {b.date()} tidak dicakup dataset mana pun (dilewati)")
    return segmen


def file_valid(path: Path) -> bool:
    if not path.exists() or path.stat().st_size < 1000:
        return False
    try:
        with xr.open_dataset(path) as d:
            return "time" in d.dims and d.sizes["time"] > 0
    except Exception:
        return False


def unduh_cmems(nama, pemilik, kandidat, variabel, batas, mulai, selesai,
                folder: Path, kedalaman=None, ulang=3):
    """Unduh per tahun; file yang sudah lengkap dilewati (bisa dilanjutkan)."""
    cm = _cm()
    pastikan(folder)
    if isinstance(variabel, str):
        variabel = [variabel]
    print(f"Memeriksa cakupan waktu dataset {nama} ...")
    segmen = rencana_segmen(kandidat, variabel[0], batas, mulai, selesai)
    x0, x1, y0, y1 = batas
    sig = inspect.signature(cm.subset).parameters
    gagal = []
    for i, (th, did, s0, s1, ver) in enumerate(segmen, 1):
        tag = "my" if "_my_" in did or "REP" in did else ("myint" if "myint" in did else "nrt")
        out = folder / f"{nama}_{th}_{tag}.nc"
        print(f"[{i}/{len(segmen)}] {out.name}  ({s0.date()} s/d {s1.date()}, {did})", flush=True)
        if file_valid(out):
            print("   sudah ada, dilewati")
            continue
        kw = dict(dataset_id=did, variables=variabel,
                  minimum_longitude=x0, maximum_longitude=x1,
                  minimum_latitude=y0, maximum_latitude=y1,
                  start_datetime=s0.strftime("%Y-%m-%dT00:00:00"),
                  end_datetime=s1.strftime("%Y-%m-%dT23:59:59"),
                  output_filename=out.name, output_directory=str(folder))
        if kedalaman is not None:
            kw.update(minimum_depth=kedalaman[0], maximum_depth=kedalaman[1])
        for k, v in dict(overwrite=True, disable_progress_bar=False).items():
            if k in sig:
                kw[k] = v
        for coba in range(1, ulang + 1):
            try:
                cm.subset(**kw)
                if file_valid(out):
                    break
                raise RuntimeError("file hasil kosong/rusak")
            except Exception as e:
                print(f"   gagal (percobaan {coba}/{ulang}): {(str(e) or type(e).__name__).splitlines()[0][:200]}")
                if out.exists():
                    out.unlink()
                if coba == ulang:
                    print("   >> dilewati. Jalankan ulang script ini nanti untuk melanjutkan.")
                    gagal.append(out.name)
                else:
                    time.sleep(10 * coba)
        if file_valid(out):
            catat_metadata(pemilik, nama=nama, sumber="Copernicus Marine Service",
                           produk_atau_dataset_id=did, versi=ver, variabel=" ".join(variabel),
                           bujur_min=x0, bujur_maks=x1, lintang_min=y0, lintang_maks=y1,
                           kedalaman="" if kedalaman is None else f"{kedalaman[0]}-{kedalaman[1]} m",
                           mulai=s0.date(), selesai=s1.date(), file=out.name)
    laporan_gagal(nama, gagal)


def laporan_gagal(nama, gagal):
    if gagal:
        print(f"\n*** PERHATIAN: {len(gagal)} file {nama} GAGAL diunduh: {', '.join(gagal)}")
        print("*** Jalankan ulang langkah unduh sampai pesan ini tidak muncul lagi. ***\n")
    else:
        print(f"\nSemua file {nama} lengkap.")


def gabung_tahunan(folder: Path, pola: str, var: str | None = None) -> xr.Dataset:
    """Gabungkan file tahunan (my/myint/nrt) menjadi satu Dataset; buang waktu ganda."""
    files = sorted(Path(folder).glob(pola))
    if not files:
        sys.exit(f"Tidak ada file {pola} di {folder}. Jalankan script unduh dulu.")
    bag = []
    for f in files:
        d = buka(f)
        if var:
            d = d[[var]]
        bag.append(d)
    ds = xr.concat(bag, dim="time", data_vars="minimal", coords="minimal",
                   compat="override", join="override")
    ds = ds.sortby("time")
    _, idx = np.unique(ds["time"].values, return_index=True)
    return ds.isel(time=np.sort(idx))


# ---------------------------------------------------------------------
# Plot peta sederhana (tanpa cartopy; daratan = abu-abu dari NaN data)
# ---------------------------------------------------------------------
def _daratan_resolusi_tinggi(ax, lon, lat, res=0.01):
    """Gambar daratan & garis pantai ~1 km (masker GLOBE, paket global-land-mask, offline)."""
    try:
        from global_land_mask import globe
    except ImportError:
        return False
    x = np.arange(float(np.min(lon)), float(np.max(lon)) + res, res)
    y = np.arange(float(np.min(lat)), float(np.max(lat)) + res, res)
    X, Y = np.meshgrid(x, y)
    darat = globe.is_land(np.clip(Y, -89.99, 89.99), np.where(X > 180, X - 360, X)).astype(float)
    ax.pcolormesh(x, y, np.ma.masked_where(darat < 0.5, darat), cmap="Greys", vmin=0, vmax=2.5,
                  shading="auto", zorder=2, antialiased=False, edgecolors="none", linewidth=0)
    ax.contour(x, y, darat, levels=[0.5], colors="0.25", linewidths=0.5, zorder=3)
    return True


def peta(ax, da, judul_peta="", cmap="RdYlBu_r", vmin=None, vmax=None, label="",
         norm=None, kotak=None):
    """Peta sederhana. Daratan & garis pantai digambar dari masker ~1 km (jika paket
    global-land-mask ada); piksel laut tanpa data tampil abu-abu muda."""
    import matplotlib.pyplot as plt
    import matplotlib.patches as mp
    cm_ = plt.get_cmap(cmap).copy()
    ada_masker = True
    try:
        import global_land_mask  # noqa: F401
    except ImportError:
        ada_masker = False
    cm_.set_bad("0.88" if ada_masker else "0.75")
    # antialiased=False & edgecolors="face": cegah garis-garis tipis (seam) antar sel
    kw = dict(cmap=cm_, shading="auto", antialiased=False, edgecolors="face", linewidth=0)
    if norm is not None:
        kw["norm"] = norm
    else:
        kw.update(vmin=vmin, vmax=vmax)
    im = ax.pcolormesh(da.lon, da.lat, da.values, **kw)
    if ada_masker:
        _daratan_resolusi_tinggi(ax, da.lon.values, da.lat.values)
        ax.set_xlim(float(da.lon.min()), float(da.lon.max()))
        ax.set_ylim(float(da.lat.min()), float(da.lat.max()))
    cb = plt.colorbar(im, ax=ax, shrink=0.85, pad=0.02)
    cb.set_label(label)
    ax.set_aspect(1 / np.cos(np.deg2rad(float(da.lat.mean()))))
    ax.set_xlabel("Bujur (°BT)")
    ax.set_ylabel("Lintang (°)")
    ax.set_title(judul_peta, fontsize=10)
    if kotak:
        for nama, isi in kotak.items():
            x0, x1, y0, y1 = isi["batas"]
            ax.add_patch(mp.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False,
                                      ec="k", lw=1, zorder=4))
    return im


def simpan_fig(fig, path: Path, sumber: str = ""):
    if sumber:
        fig.text(0.01, 0.005, f"Sumber: {sumber}", fontsize=7, color="0.3")
    pastikan(Path(path).parent)
    try:
        # sisakan ruang di bawah untuk baris "Sumber:" agar tidak menimpa label sumbu
        m = min(0.12, 0.30 / fig.get_size_inches()[1])
        fig.set_layout_engine("constrained", rect=(0, m, 1, 1 - m / 3))
        fig.savefig(path, dpi=150, bbox_inches="tight")
    except Exception:
        fig.set_layout_engine("none")
        fig.savefig(path, dpi=150, bbox_inches="tight")
    import matplotlib.pyplot as plt
    plt.close(fig)
    print(f"   gambar: {Path(path).relative_to(ROOT)}")
