"""
OS3002 - Oseanografi Pantai
Dashboard: Selat Ombai dan Laut Sawu (2005-2024)

Oceanographic Research Dashboard
Seluruh data dan angka dibaca dari folder data/derived.

Kebutuhan minimal (requirements.txt):
    streamlit>=1.50
    pandas>=2.1
    numpy
    plotly
    xarray
    netCDF4
    pyyaml
"""

import re
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import xarray as xr
import yaml


# ================================================================
# 1. KONFIGURASI DASAR
# ================================================================

ROOT = Path(__file__).resolve().parents[1]

DM = ROOT / "data/derived/moke"
DN = ROOT / "data/derived/nadila"
DP = ROOT / "data/derived/prediksi"
DA = ROOT / "data/derived/azka"
DR = ROOT / "data/derived/raza"
FIG = ROOT / "figures"

st.set_page_config(
    page_title="Selat Ombai & Laut Sawu | OS3002",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded"
)

PAL = [
    "#087E8B", "#F4A261", "#2A9D8F", "#D95D5D",
    "#7768AE", "#E9C46A", "#00A6A6", "#6A994E"
]

NB = [
    "Januari", "Februari", "Maret", "April",
    "Mei", "Juni", "Juli", "Agustus",
    "September", "Oktober", "November", "Desember"
]

NAMA_BULAN = {
    i: nama for i, nama in enumerate(NB, start=1)
}


# ================================================================
# 2. DESAIN VISUAL DASHBOARD — DEEP OCEAN SCIENTIFIC
# ================================================================

CSS = """
<style>

/* ============================================================
   GLOBAL BACKGROUND
   ============================================================ */

.stApp {
    background:
        radial-gradient(ellipse at 12% 0%,
            rgba(0, 190, 220, .13), transparent 32%),
        radial-gradient(ellipse at 92% 18%,
            rgba(0, 119, 182, .14), transparent 34%),
        radial-gradient(ellipse at 50% 100%,
            rgba(0, 166, 166, .08), transparent 40%),
        linear-gradient(145deg,
            #061522 0%,
            #091D2B 42%,
            #0B2433 100%);
    color: #E4F1F5;
}

/* Subtle scientific grid texture */
.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;
    opacity: .13;
    background-image:
        linear-gradient(rgba(102, 205, 220, .08) 1px, transparent 1px),
        linear-gradient(90deg, rgba(102, 205, 220, .08) 1px, transparent 1px);
    background-size: 48px 48px;
    mask-image: linear-gradient(to bottom, black, transparent 85%);
}

.block-container {
    position: relative;
    z-index: 1;
    padding-top: 1.8rem;
    padding-bottom: 3.5rem;
    max-width: 1500px;
}

/* ============================================================
   GENERAL TEXT
   ============================================================ */

.stApp,
.stApp p,
.stApp label,
.stApp span,
.stApp li {
    color: #D8E8EE;
}

h1, h2, h3, h4 {
    color: #EAF7FA !important;
    font-weight: 750 !important;
    letter-spacing: -.3px;
}

h2 {
    border-bottom: 1px solid rgba(105, 190, 210, .18);
    padding-bottom: 9px;
}

h3 {
    color: #8EDCE8 !important;
}

[data-testid="stCaptionContainer"] p {
    color: #8FAFBC !important;
    font-size: .82rem;
}

/* ============================================================
   SIDEBAR
   ============================================================ */

section[data-testid="stSidebar"] {
    background:
        radial-gradient(circle at 50% 0%,
            rgba(0, 190, 220, .15), transparent 35%),
        linear-gradient(180deg,
            #071A28 0%,
            #0A2637 55%,
            #0B3445 100%);
    border-right: 1px solid rgba(99, 205, 220, .18);
}

section[data-testid="stSidebar"] * {
    color: #E2F3F7;
}

section[data-testid="stSidebar"] [data-testid="stSidebarNav"] {
    padding-top: 1rem;
}

section[data-testid="stSidebar"] hr {
    border-color: rgba(130, 210, 225, .2);
}

section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #C5DCE4;
}

/* Sidebar inputs */
section[data-testid="stSidebar"] [data-baseweb="select"] > div,
section[data-testid="stSidebar"] [data-baseweb="input"] > div {
    background: #102F40;
    border-color: #286075;
}

/* ============================================================
   HERO HEADER
   ============================================================ */

.hero {
    position: relative;
    overflow: hidden;
    isolation: isolate;
    background:
        radial-gradient(circle at 78% 18%,
            rgba(0, 210, 230, .22), transparent 25%),
        radial-gradient(circle at 95% 100%,
            rgba(0, 119, 182, .30), transparent 35%),
        linear-gradient(115deg,
            #071B2B 0%,
            #0A3045 42%,
            #07566B 75%,
            #087E8B 100%);
    color: #F4FCFF;
    padding: 42px 44px;
    border-radius: 22px;
    margin-bottom: 26px;
    border: 1px solid rgba(125, 220, 235, .28);
    box-shadow:
        0 18px 45px rgba(0, 0, 0, .28),
        inset 0 1px 0 rgba(255, 255, 255, .10);
}

.hero::before {
    content: "";
    position: absolute;
    z-index: -1;
    width: 390px;
    height: 390px;
    right: -100px;
    top: -190px;
    border-radius: 50%;
    border: 1px solid rgba(160, 235, 245, .20);
    box-shadow:
        0 0 0 35px rgba(160, 235, 245, .035),
        0 0 0 75px rgba(160, 235, 245, .025),
        0 0 0 120px rgba(160, 235, 245, .018);
}

.hero::after {
    content: "〰";
    position: absolute;
    right: 35px;
    bottom: -65px;
    font-size: 190px;
    color: rgba(210, 250, 255, .10);
    transform: rotate(-15deg);
    pointer-events: none;
}

.hero h1 {
    position: relative;
    color: #FFFFFF !important;
    margin: 0 0 12px 0;
    font-size: clamp(2rem, 4vw, 2.8rem);
    font-weight: 850;
    line-height: 1.2;
    letter-spacing: -.8px;
}

.hero p {
    position: relative;
    color: #D0EEF3 !important;
    margin: 0;
    font-size: 1rem;
    line-height: 1.75;
}

/* ============================================================
   KPI CARDS
   ============================================================ */

.kpi {
    position: relative;
    overflow: hidden;
    border-radius: 17px;
    padding: 21px 20px;
    color: #F4FCFF;
    min-height: 125px;
    border: 1px solid rgba(170, 230, 240, .20);
    box-shadow:
        0 9px 22px rgba(0, 0, 0, .20),
        inset 0 1px 0 rgba(255, 255, 255, .10);
    transition: transform .22s ease, box-shadow .22s ease;
}

.kpi::after {
    content: "";
    position: absolute;
    width: 110px;
    height: 110px;
    right: -38px;
    bottom: -55px;
    border-radius: 50%;
    border: 1px solid rgba(255, 255, 255, .18);
    box-shadow: 0 0 0 15px rgba(255, 255, 255, .035);
}

.kpi:hover {
    transform: translateY(-4px);
    box-shadow:
        0 14px 28px rgba(0, 0, 0, .28),
        0 0 18px rgba(0, 190, 220, .12);
}

.kpi .v {
    position: relative;
    z-index: 1;
    font-size: clamp(1.5rem, 2.2vw, 2.1rem);
    font-weight: 850;
    line-height: 1.2;
    color: #FFFFFF;
    overflow-wrap: anywhere;
}

.kpi .l {
    position: relative;
    z-index: 1;
    font-size: .84rem;
    margin-top: 9px;
    color: #D5EDF2;
    line-height: 1.45;
}

.k1 {
    background: linear-gradient(135deg, #07566B, #087E8B);
}

.k2 {
    background: linear-gradient(135deg, #086B68, #159A91);
}

.k3 {
    background: linear-gradient(135deg, #98552C, #C77B3D);
}

.k4 {
    background: linear-gradient(135deg, #49447F, #7065AE);
}

/* ============================================================
   INFORMATION CARDS
   ============================================================ */

.card {
    background: linear-gradient(135deg,
        rgba(18, 49, 65, .96),
        rgba(13, 39, 54, .96));
    border: 1px solid rgba(105, 190, 210, .18);
    border-left: 4px solid #16B8C8;
    border-radius: 14px;
    padding: 19px 21px;
    margin: 10px 0;
    color: #DCEEF2;
    box-shadow: 0 7px 20px rgba(0, 0, 0, .16);
}

.verdict {
    background:
        radial-gradient(circle at 90% 10%,
            rgba(255, 255, 255, .12), transparent 30%),
        linear-gradient(115deg, #762F46, #A94C3C);
    color: #FFFFFF;
    border: 1px solid rgba(255, 210, 200, .25);
    border-radius: 17px;
    padding: 23px 27px;
    font-size: 1.05rem;
    line-height: 1.7;
    margin-bottom: 20px;
    box-shadow: 0 9px 25px rgba(0, 0, 0, .20);
}

.verdict b {
    color: #FFFFFF;
    font-size: 1.85rem;
}

.verdict i {
    color: #FFE6DE;
}

.read {
    background: linear-gradient(120deg,
        rgba(15, 53, 69, .97),
        rgba(12, 43, 59, .97));
    border: 1px solid rgba(100, 195, 215, .18);
    border-left: 4px solid #E9A23B;
    border-radius: 12px;
    padding: 15px 19px;
    margin: 12px 0 21px 0;
    color: #D6EAF0;
    font-size: .93rem;
    line-height: 1.75;
    box-shadow: 0 5px 16px rgba(0, 0, 0, .13);
}

.read b {
    color: #F4C36D;
}

/* ============================================================
   TABS
   ============================================================ */

.stTabs [data-baseweb="tab-list"] {
    gap: 7px;
    flex-wrap: wrap;
    background: rgba(12, 38, 53, .90);
    padding: 8px;
    border: 1px solid rgba(100, 190, 210, .16);
    border-radius: 14px;
}

.stTabs [data-baseweb="tab"] {
    background: rgba(26, 67, 84, .78);
    border: 1px solid rgba(110, 190, 210, .12);
    border-radius: 10px;
    padding: 10px 16px;
    color: #BBD7E0;
    font-weight: 650;
    transition: all .2s ease;
}

.stTabs [data-baseweb="tab"]:hover {
    background: rgba(17, 105, 125, .65);
    color: #FFFFFF;
}

.stTabs [aria-selected="true"] {
    background: linear-gradient(120deg, #087E8B, #0AA6B5) !important;
    color: #FFFFFF !important;
    border-color: rgba(125, 235, 245, .45) !important;
    box-shadow: 0 3px 13px rgba(0, 166, 181, .22);
}

.stTabs [aria-selected="true"] p,
.stTabs [aria-selected="true"] span {
    color: #FFFFFF !important;
}

/* ============================================================
   INPUTS AND SELECTORS
   ============================================================ */

.stApp [data-baseweb="select"] > div,
.stApp [data-baseweb="input"] > div,
.stApp [data-baseweb="textarea"] > div {
    background: #102D3E;
    border-color: #28576A;
    color: #EAF7FA;
    border-radius: 9px;
}

.stApp [data-baseweb="select"] input,
.stApp [data-baseweb="input"] input,
.stApp textarea {
    color: #EAF7FA !important;
}

.stApp [data-baseweb="select"] svg {
    fill: #9CCBD7;
}

.stApp [data-testid="stNumberInput"] button {
    background: #17465A;
    color: #EAF7FA;
    border-color: #28576A;
}

.stApp [data-testid="stSlider"] [role="slider"] {
    background: #16B8C8;
    border-color: #B5F5FA;
}

.stApp [data-testid="stCheckbox"] label,
.stApp [data-testid="stRadio"] label {
    color: #D8EAF0;
}

/* ============================================================
   DATA TABLES
   Keep table surface light for readability.
   ============================================================ */

div[data-testid="stDataFrame"] {
    background: #F4F8FA;
    border: 1px solid #A9C8D2;
    border-radius: 12px;
    padding: 5px;
    box-shadow: 0 7px 20px rgba(0, 0, 0, .17);
}

div[data-testid="stDataFrame"] * {
    color: #173B4B;
}

/* ============================================================
   EXPANDERS
   ============================================================ */

.stApp [data-testid="stExpander"] {
    background: rgba(15, 45, 61, .82);
    border: 1px solid rgba(100, 190, 210, .18);
    border-radius: 12px;
}

.stApp [data-testid="stExpander"] summary {
    color: #DDF1F5;
    font-weight: 650;
}

/* ============================================================
   METRICS
   ============================================================ */

[data-testid="stMetric"] {
    background: rgba(15, 48, 65, .85);
    border: 1px solid rgba(100, 190, 210, .17);
    border-radius: 13px;
    padding: 15px 17px;
}

[data-testid="stMetricLabel"] {
    color: #9FC7D2 !important;
}

[data-testid="stMetricValue"] {
    color: #F1FCFF !important;
}

/* ============================================================
   PLOTLY CHART CONTAINERS
   ============================================================ */

.stPlotlyChart {
    background: rgba(13, 39, 54, .45);
    border: 1px solid rgba(100, 190, 210, .13);
    border-radius: 14px;
    padding: 5px;
    box-shadow: 0 6px 18px rgba(0, 0, 0, .12);
}

/* ============================================================
   FOOTER
   ============================================================ */

.dashboard-footer {
    position: relative;
    overflow: hidden;
    margin-top: 58px;
    padding: 32px 36px;
    border-radius: 20px;
    background:
        radial-gradient(circle at 90% 5%,
            rgba(0, 190, 220, .18), transparent 30%),
        linear-gradient(120deg,
            #061725 0%,
            #0A3045 55%,
            #07566B 100%);
    color: #FFFFFF;
    border: 1px solid rgba(125, 220, 235, .22);
    box-shadow: 0 12px 30px rgba(0, 0, 0, .22);
}

.dashboard-footer h3 {
    color: #FFFFFF !important;
    margin: 0 0 8px 0;
}

.dashboard-footer p {
    color: #C7E4EB !important;
    margin: 4px 0;
    font-size: .9rem;
    line-height: 1.65;
}

.footer-line {
    height: 1px;
    background: rgba(160, 225, 235, .22);
    margin: 19px 0;
}

/* ============================================================
   SCROLLBAR
   ============================================================ */

::-webkit-scrollbar {
    width: 9px;
    height: 9px;
}

::-webkit-scrollbar-track {
    background: #081C29;
}

::-webkit-scrollbar-thumb {
    background: #286477;
    border-radius: 10px;
}

::-webkit-scrollbar-thumb:hover {
    background: #16A6B5;
}

/* ============================================================
   RESPONSIVE
   ============================================================ */

@media (max-width: 768px) {
    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    .hero {
        padding: 27px 23px;
        border-radius: 17px;
    }

    .hero h1 {
        font-size: 1.8rem;
    }

    .kpi {
        padding: 16px;
        min-height: 110px;
    }

    .kpi .v {
        font-size: 1.55rem;
    }

    .dashboard-footer {
        padding: 25px 22px;
    }
}

</style>
"""

st.markdown(CSS, unsafe_allow_html=True)

# ================================================================
# 3. IDENTITAS SIDEBAR
# ================================================================

st.sidebar.markdown("""
<div style="
    padding:18px 12px;
    border:1px solid rgba(255,255,255,.22);
    border-radius:14px;
    background:rgba(255,255,255,.08);
    margin-bottom:20px;
">
    <div style="font-size:30px;">🌊</div>
    <div style="font-weight:800;font-size:16px;">
        OCEANOGRAPHIC DASHBOARD
    </div>
    <div style="font-size:12px;color:#BDEAF0;margin-top:5px;">
        Selat Ombai & Laut Sawu
    </div>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("""
<div style="
    position:fixed;
    bottom:22px;
    left:15px;
    width:225px;
    padding:14px;
    border-top:1px solid rgba(255,255,255,.3);
    background:#07566B;
    z-index:999;
">
    <div style="font-size:11px;color:#A8DCE4;">
        MATA KULIAH
    </div>
    <div style="font-weight:800;font-size:15px;">
        OS3002
    </div>
    <div style="font-size:13px;">
        Oseanografi Pantai
    </div>
    <div style="font-size:10px;color:#BDEAF0;margin-top:7px;">
        Ocean • Climate • Circulation
    </div>
</div>
""", unsafe_allow_html=True)


# ================================================================
# 4. FUNGSI PEMBACA DATA
# ================================================================

@st.cache_data
def csv(p, **kw):
    return pd.read_csv(p, **kw)


@st.cache_data
def nc(p):
    with xr.open_dataset(p) as d:
        return d.load()


@st.cache_data
def cfg():
    with open(ROOT / "config.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


@st.cache_data
def manual():
    """Membaca prediksi/data_manual.yaml; kosong jika file tidak ada."""
    p = ROOT / "prediksi/data_manual.yaml"
    if not p.exists():
        return {}
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def teks(p, bawaan=""):
    p = Path(p)
    return p.read_text(encoding="utf-8") if p.exists() else bawaan

def html(s):
    """Merapatkan HTML: hapus indentasi dan baris kosong agar tidak dibaca sebagai blok kode."""
    return "\n".join(l.strip() for l in s.splitlines() if l.strip())

def fmt(x, n=1):
    return f"{x:,.{n}f}".replace(",", "§").replace(".", ",").replace("§", ".")


def bersih(s):
    """Menghapus nama anggota dari teks sumber untuk dashboard publik."""
    s = str(s)
    for a, b in [
        (r"transpor Ekman Raza", "transpor Ekman ERA5"),
        (r"hasil Raza", "hasil analisis angin ERA5"),
        (r"pasut Azka", "pasut HAMTIDE11a"),
        (r"\b(Raza|Azka|Moke|Nadila|Nadia)\b", "analisis")
    ]:
        s = re.sub(a, b, s)
    return s


def kpi(col, cls, v, l):
    col.markdown(
        f'<div class="kpi {cls}">'
        f'<div class="v">{v}</div>'
        f'<div class="l">{l}</div></div>',
        unsafe_allow_html=True
    )


def baca(t):
    st.markdown(
        f'<div class="read">💡 <b>Cara membaca:</b> {t}</div>',
        unsafe_allow_html=True
    )


def nama_bulan(tanggal):
    """Mengubah tanggal menjadi nama bulan bahasa Indonesia."""
    return (
        f"{NAMA_BULAN[tanggal.month]} "
        f"{tanggal.year}"
    )


def judul_kolom(nama):
    """Mengubah nama kolom menjadi Title Case tanpa underscore."""
    nama = str(nama).replace("_", " ")
    nama = re.sub(r"\s+", " ", nama).strip()

    hasil = nama.title()

    pengganti = {
        "Sst": "SST",
        "Chl": "Klorofil-a",
        "Iod": "IOD",
        "Dmi": "DMI",
        "Sv": "Sv",
        "M2": "M2",
        "U3": "U³",
        "Id": "ID",
        "Era5": "ERA5",
        "Kz": "Kz",
        "Log10": "Log10",
        "T S": "T–S",
        "Argo": "Argo",
    }

    for lama, baru in pengganti.items():
        hasil = re.sub(
            rf"\b{re.escape(lama)}\b",
            baru,
            hasil
        )

    return hasil


def tabel(data, height=None):
    """Menampilkan tabel dengan format seragam."""

    if data is None:
        st.warning("Data tabel tidak tersedia.")
        return

    data = data.copy()

    if data.empty:
        st.info("Tidak ada data untuk ditampilkan.")
        return

    data.columns = [judul_kolom(c) for c in data.columns]

    styler = (
        data.style
        .set_properties(**{
            "text-align": "right",
            "padding": "9px 12px",
            "border-bottom": "1px solid #DCE9ED",
        })
     .set_table_styles([
    {
        "selector": "th",
        "props": [
            ("text-align", "right"),
            ("font-weight", "800"),
            ("background-color", "#D7EAF0"),
            ("color", "#10384B"),
            ("padding", "12px"),
            ("border-bottom", "2px solid #8AB8C5"),
        ]
    },
    {
        "selector": "td",
        "props": [
            ("text-align", "right"),
            ("color", "#193D4D"),
            ("background-color", "#F5F9FA"),
            ("padding", "9px 12px"),
            ("border-bottom", "1px solid #D6E5E9"),
        ]
    }
])
    )

    kwargs = {
        "hide_index": True,
        "width": "stretch",
    }

    if height is not None:
        if (
            isinstance(height, (int, float))
            and not isinstance(height, bool)
            and np.isfinite(height)
            and height > 0
        ):
            kwargs["height"] = int(height)

    st.dataframe(styler, **kwargs)


def tema(f, h=420, **kw):
    """
    Tema grafik Deep Ocean Scientific.
    Digunakan untuk grafik deret waktu, scatter, dan bar.
    Peta tematik tetap menggunakan colorscale ilmiah masing-masing.
    """

    f.update_layout(
        template="plotly_dark",
        colorway=[
            "#28C7D8",
            "#F4A261",
            "#43C6AC",
            "#F07178",
            "#A78BFA",
            "#E9C46A",
            "#5CC8FF",
            "#A3BE8C"
        ],
        height=h,
        margin=dict(l=15, r=15, t=55, b=15),

        font=dict(
            family="Arial, sans-serif",
            size=12,
            color="#D8EAF0"
        ),

        title=dict(
            font=dict(
                size=17,
                color="#EAF7FA"
            ),
            x=0.02,
            xanchor="left"
        ),

        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#102A3A",

        legend=dict(
            orientation="h",
            y=-0.22,
            x=0,
            bgcolor="rgba(8, 27, 40, .55)",
            bordercolor="rgba(120, 190, 210, .16)",
            borderwidth=1,
            font=dict(
                color="#C9E1E8",
                size=11
            )
        ),

        hoverlabel=dict(
            bgcolor="#0B2637",
            bordercolor="#28C7D8",
            font=dict(
                color="#F1FAFC",
                size=12
            )
        ),

        xaxis=dict(
            showgrid=True,
            gridcolor="rgba(160, 205, 220, .12)",
            zerolinecolor="rgba(160, 205, 220, .25)",
            linecolor="rgba(160, 205, 220, .25)",
            tickfont=dict(color="#BBD3DC"),
            title_font=dict(color="#D8EAF0")
        ),

        yaxis=dict(
            showgrid=True,
            gridcolor="rgba(160, 205, 220, .12)",
            zerolinecolor="rgba(160, 205, 220, .25)",
            linecolor="rgba(160, 205, 220, .25)",
            tickfont=dict(color="#BBD3DC"),
            title_font=dict(color="#D8EAF0")
        ),

        **kw
    )

    return f


def bulan_axis(f):
    f.update_xaxes(
        tickmode="array",
        tickvals=list(range(1, 13)),
        ticktext=NB
    )
    f.add_vrect(
        x0=5.5, x1=9.5,
        fillcolor="#00B4D8",
        opacity=0.12,
        line_width=0,
        annotation_text="Musim Timur",
        annotation_position="top left"
    )
    return f


def kotak_di_peta(fig):
    for k, v in C["kotak"].items():
        x0, x1, y0, y1 = v["batas"]
        fig.add_shape(
            type="rect",
            x0=x0, x1=x1, y0=y0, y1=y1,
            line=dict(color="#111", width=1.2)
        )
        fig.add_annotation(
            x=x0, y=y1,
            text=v["label"],
            showarrow=False,
            xanchor="left",
            yanchor="bottom",
            font=dict(size=9, color="#111"),
            bgcolor="rgba(255,255,255,.6)"
        )
    return fig


def peta(da, judul, skala, satuan, zmid=None, h=520, zlog=False):
    z = np.log10(da.values) if zlog else da.values

    f = go.Figure(
        go.Heatmap(
            x=da.lon.values,
            y=da.lat.values,
            z=z,
            colorscale=skala,
            zmid=zmid,
            colorbar=dict(title=satuan),
            hovertemplate=(
                "%{x:.2f}°BT, %{y:.2f}°<br>"
                "%{z:.3f}<extra></extra>"
            )
        )
    )

    f = kotak_di_peta(f)

    f.update_layout(
        title=judul,
        xaxis_title="Bujur (°BT)",
        yaxis_title="Lintang (°)",
        yaxis_scaleanchor="x",
        plot_bgcolor="#DCEAF0",
        height=h,
        margin=dict(l=10, r=10, t=50, b=10)
    )

    return f


# ================================================================
# 5. MEMUAT DATA UTAMA
# ================================================================

C = cfg()
KOTAK = {k: v["label"] for k, v in C["kotak"].items()}

pk = csv(DM / "tabel_puncak_musiman.csv").set_index("kotak")
ko = csv(DM / "tabel_komposit_iod_kotak.csv")

sj = ko[
    (ko.kotak == "pantai_sel_sumba") &
    (ko.musim == "JJA")
].set_index("variabel")

trs = csv(DN / "transpor_ombai_statistik.csv").iloc[0]


# ================================================================
# 6. HEADER UTAMA
# ================================================================

st.markdown(html("""
<div class="hero">

    <div style="
        font-size:12px;
        letter-spacing:3px;
        font-weight:700;
        color:#BDEAF0;
        margin-bottom:12px;
    ">
        OS3002 · OSEANOGRAFI PANTAI
    </div>

    <h1>🌊 Laut Sawu & Arlindo</h1>

    <p style="font-size:1.15rem;font-weight:600;">
        Kapan Laut Menjadi Subur, dan Bagaimana
        Sifat Massa Air Berubah Sepanjang Perjalanan?
    </p>

    <p style="margin-top:14px;">
        Selat Ombai · Laut Sawu · Selat Sumba
        <br>
        119–126° BT | 8–11° LS | Periode 2005–2024
    </p>

</div>
"""), unsafe_allow_html=True)


tab = st.tabs([
    "🏠 Ringkasan",
    "🗺️ Peta",
    "📈 Deret Waktu",
    "🎯 Prediksi vs Hasil",
    "⚖️ Uji Klaim",
    "🧮 Kalkulator",
    "🧪 Skenario",
    "📚 Metode & Data"
])


# ================================================================
# 7. RINGKASAN
# ================================================================

with tab[0]:

    c = st.columns(4)

    kpi(
        c[0], "k1",
        NB[int(pk.loc["pantai_sel_sumba", "bulan_chl_maks"]) - 1],
        "Bulan paling subur (puncak klorofil)"
    )

    kpi(
        c[1], "k2",
        f"{fmt(pk.loc['pantai_sel_sumba', 'rasio_chl_maks_min'],1)}×",
        "Klorofil puncak dibanding terendah, selatan Sumba"
    )

    kpi(
        c[2], "k3",
        f"{fmt(sj.loc['sst','anom_IODpos'],2)} °C",
        "Anomali suhu laut saat IOD positif (Juni–Agustus)"
    )

    kpi(
        c[3], "k4",
        f"{fmt(trs.rata2_Sv,1)} Sv",
        "Aliran Arlindo di Selat Ombai (ke barat)"
    )

    st.markdown("")

    a, b = st.columns([1.1, 1])

    with a:
        st.markdown(
            teks(ROOT / "dashboard/teks/ringkasan_stakeholder.md")
        )

    with b:
        kl = csv(DM / "klimatologi_kotak.csv")

        f = go.Figure()

        for k_, col in [
            ("pantai_sel_sumba", PAL[0]),
            ("selat_sumba", PAL[1]),
            ("selat_ombai", PAL[2])
        ]:
            f.add_trace(
                go.Scatter(
                    x=kl.bulan,
                    y=kl[f"chl_{k_}"],
                    name=KOTAK[k_],
                    line=dict(width=3, color=col)
                )
            )

        f.update_yaxes(title="Klorofil-a (mg/m³)")

        st.plotly_chart(
            tema(
                bulan_axis(f),
                380,
                title="Kapan Laut Menjadi Subur? Klorofil per Bulan"
            ),
            width="stretch"
        )

        baca(
            "Semakin tinggi garis, semakin banyak plankton. "
            "Bidang biru = musim timur (Juni–September), "
            "saat angin memicu upwelling dan air dingin kaya zat hara "
            "naik ke permukaan."
        )


# ================================================================
# 8. PETA
# ================================================================

with tab[1]:

    sub = st.tabs([
        "Suhu & Klorofil",
        "Pasut & Mixing",
        "Angin & Ekman"
    ])

    # SUHU DAN KLOROFIL
    with sub[0]:

        c1, c2, c3 = st.columns(3)

        var = c1.selectbox(
            "Apa yang Ditampilkan?",
            ["Suhu laut (SST)", "Klorofil-a",
             "Anomali suhu", "Anomali klorofil"]
        )

        mode = c2.radio(
            "Waktu",
            ["Rata-rata tiap bulan (20 tahun)",
             "Satu bulan tertentu"]
        )

        klim_mode = mode.startswith("Rata")

        if var == "Suhu laut (SST)":

            ds = nc(
                DM / (
                    "ostia_klimatologi.nc"
                    if klim_mode else "ostia_bulanan.nc"
                )
            )[
                "sst_klim_bulanan"
                if klim_mode else "sst"
            ]

            skala, sat, zl, zm = "RdYlBu_r", "°C", False, None

        elif var == "Klorofil-a":

            ds = nc(
                DM / (
                    "klorofil_klimatologi.nc"
                    if klim_mode else "klorofil_bulanan.nc"
                )
            )[
                "chl_klim_bulanan"
                if klim_mode else "chl"
            ]

            skala, sat, zl, zm = "YlGn", "log10 mg/m³", True, None

        elif var == "Anomali suhu":

            ds = nc(DM / "ostia_anomali.nc")["sst_anom"]
            skala, sat, zl, zm = "RdBu_r", "°C", False, 0
            klim_mode = False

        else:

            ds = nc(DM / "klorofil_anomali.nc")["log10chl_anom"]
            skala, sat, zl, zm = "BrBG", "log10", False, 0
            klim_mode = False

        if klim_mode:

            m = c3.select_slider(
                "Bulan",
                list(range(1, 13)),
                value=8,
                format_func=lambda i: NB[i - 1]
            )

            da = ds.sel(month=m)
            jd = f"{var}: Rata-rata {NB[m-1]} 2005–2024"

        else:

            w = list(pd.to_datetime(ds.time.values))

            t = c3.select_slider(
                "Bulan",
                w,
                value=w[-5] if len(w) >= 5 else w[-1],
                format_func=nama_bulan
            )

            da = ds.sel(time=t)
            jd = f"{var}: {nama_bulan(t)}"

        st.plotly_chart(
            peta(da, jd, skala, sat, zm, zlog=zl),
            width="stretch"
        )

        baca(
            "Geser bulan ke Agustus: perairan selatan Sumba–Sawu "
            "menjadi biru (dingin) dan hijau pekat (subur). "
            "Anomali adalah selisih dari rata-rata bulan yang sama. "
            "Merah = lebih hangat atau kurang subur dari biasanya "
            "pada peta suhu. Kotak hitam = area yang dianalisis."
        )

        st.caption(
            "Sumber: CMEMS OSTIA L4 (SST) dan "
            "CMEMS Ocean Colour L4 gap-free (klorofil)."
        )

    # PASUT DAN MIXING
    with sub[1]:

        g = nc(DA / "grid_h_U3_sawu_0125deg.nc")

        opsi = {
            "log10 h/U³ (indeks mixing dasar)": "log10_h_U3_eq",
            "Arus pasut M2 (m/s)": "U_M2",
            "Kedalaman (m)": "h"
        }

        pil = st.selectbox("Besaran", list(opsi))

        st.plotly_chart(
            peta(g[opsi[pil]], pil, "Viridis", "", h=480),
            width="stretch"
        )

        baca(
            "log10(h/U³) kecil (<2) berarti pasut mampu mengaduk "
            "seluruh kolom air. Di Selat Ombai dan Sumba nilainya "
            "sekitar 5–6 (minimum 4,7), jauh di atas ambang. "
            "Pengadukan dapat berasal dari gelombang internal."
        )

        c = st.columns(2)

        c[0].image(
            str(FIG / "azka/G1_peta_batimetri_penampang.png"),
            caption="Batimetri dan Penampang Selat"
        )

        c[1].image(
            str(FIG / "azka/G3_peta_arus_pasut.png"),
            caption="Arus Pasut M2"
        )

        st.caption(
            "Sumber: ETOPO 2022 (batimetri), HAMTIDE11a (arus pasut)."
        )

    # ANGIN DAN EKMAN
    with sub[2]:

        c = st.columns(2)

        c[0].image(
            str(FIG / "raza/peta_transpor_Ekman.png"),
            caption="Transpor Ekman"
        )

        c[1].image(
            str(FIG / "raza/peta_Ekman_pumping.png"),
            caption="Ekman Pumping"
        )

        baca(
            "Transpor Ekman positif = air permukaan terdorong "
            "menjauhi pantai sehingga air dalam naik (upwelling). "
            "Terkuat Juni–Juli di selatan Sumba, Sawu, dan Timor."
        )

        st.caption(
            "Sumber: ERA5 (ECMWF), tegangan angin bulanan 0,25°."
        )


# ================================================================
# 9. DERET WAKTU
# ================================================================

with tab[2]:

    sub = st.tabs([
        "🐟 Kesuburan",
        "🌡️ Pengaruh IOD",
        "🌊 Arus Arlindo",
        "🌙 Pasut",
        "💨 Angin"
    ])

    # KESUBURAN
    with sub[0]:

        k = st.multiselect(
            "Lokasi",
            list(KOTAK),
            default=[
                x for x in
                ["pantai_sel_sumba", "selat_sumba", "sawu_tengah"]
                if x in KOTAK
            ],
            format_func=KOTAK.get
        )

        if not k:
            st.warning("Pilih minimal satu lokasi.")
            k = [list(KOTAK)[0]]

        bul = csv(DM / "bulanan_kotak.csv", parse_dates=["bulan"])

        for v, jd, sat in [
            ("sst", "Suhu Laut Bulanan", "°C"),
            ("chl", "Klorofil-a Bulanan", "mg/m³")
        ]:

            d = bul.melt(
                "bulan",
                [f"{v}_{x}" for x in k],
                "lokasi"
            )

            d["lokasi"] = (
                d.lokasi.str.replace(f"{v}_", "", regex=False)
                .map(KOTAK)
            )

            f = px.line(
                d,
                x="bulan",
                y="value",
                color="lokasi",
                log_y=(v == "chl"),
                labels={
                    "value": sat,
                    "bulan": "",
                    "lokasi": "Lokasi"
                }
            )

            st.plotly_chart(
                tema(f, 340, title=jd),
                width="stretch"
            )

        baca(
            "Suhu turun dan klorofil naik tiap pertengahan tahun "
            "(musim timur). Klorofil memakai skala log: "
            "selisih satu garis kisi berarti beberapa kali lipat."
        )

        tabel(
            pk[[
                "label",
                "bulan_sst_min",
                "sst_min_C",
                "amplitudo_sst_C",
                "bulan_chl_maks",
                "chl_maks",
                "rasio_chl_maks_min"
            ]].rename(columns={
                "label": "Lokasi",
                "bulan_sst_min": "Bulan terdingin",
                "sst_min_C": "SST minimum (°C)",
                "amplitudo_sst_C": "Amplitudo (°C)",
                "bulan_chl_maks": "Bulan klorofil puncak",
                "chl_maks": "Klorofil puncak (mg/m³)",
                "rasio_chl_maks_min": "Rasio puncak terhadap minimum (×)"
            })
        )

    # PENGARUH IOD
    with sub[1]:

        iy = csv(DM / "iod_years.csv")

        c = st.columns(2)

        lok = c[0].selectbox(
            "Lokasi",
            list(KOTAK),
            index=min(3, len(KOTAK) - 1),
            format_func=KOTAK.get
        )

        vv = c[1].radio(
            "Variabel",
            ["Suhu laut", "Klorofil-a"],
            horizontal=True
        )

        v = "sst" if vv == "Suhu laut" else "chl"

        bul = csv(DM / "bulanan_kotak.csv", parse_dates=["bulan"])

        s = bul[
            [("sst_" if v == "sst" else "chl_") + lok, "bulan"]
        ].copy()

        s.columns = ["x", "bulan"]

        s = (
            s[s.bulan.dt.month.isin([9, 10, 11])]
            .groupby(s.bulan.dt.year).x.mean()
        )

        s = np.log10(s) if v == "chl" else s

        an = (
            (s - s.mean())
            .rename("anom")
            .reset_index()
            .rename(columns={"bulan": "tahun"})
        )

        d = an.merge(iy, on="tahun")

        f = px.scatter(
            d,
            x="dmi_son",
            y="anom",
            color="kelas_iod",
            text="tahun",
            color_discrete_map={
                "IOD+": "#D62828",
                "IOD-": "#0077B6",
                "netral": "#8D99AE"
            },
            labels={
                "dmi_son": "Indeks IOD (DMI, September–November, °C)",
                "anom": "Anomali September–November " +
                        ("(°C)" if v == "sst" else "(log10)"),
                "kelas_iod": "Fase IOD"
            }
        )

        f.update_traces(
            textposition="top center",
            marker=dict(size=11)
        )

        p = np.polyfit(d.dmi_son, d.anom, 1)

        xs = np.array([
            d.dmi_son.min(),
            d.dmi_son.max()
        ])

        f.add_trace(
            go.Scatter(
                x=xs,
                y=np.polyval(p, xs),
                mode="lines",
                line=dict(color="#333", dash="dash"),
                name="Tren"
            )
        )

        r = np.corrcoef(d.dmi_son, d.anom)[0, 1]

        st.plotly_chart(
            tema(
                f,
                460,
                title=f"{KOTAK[lok]}: {vv} vs Indeks IOD (r = {fmt(r,2)}, 20 tahun)"
            ),
            width="stretch"
        )

        baca(
            "Tiap titik adalah satu tahun. Titik merah (IOD positif) "
            "menunjukkan hubungan antara fase IOD dan kondisi laut. "
            "Keempat tahun IOD positif juga tahun El Niño, sehingga "
            "kedua pengaruh belum dapat dipisahkan."
        )

        kk = ko[(ko.variabel == v) & (ko.kotak == lok)]

        f2 = go.Figure()

        for fase, col, key in [
            ("IOD+", "#D62828", "anom_IODpos"),
            ("netral", "#8D99AE", "anom_netral"),
            ("IOD−", "#0077B6", "anom_IODneg")
        ]:

            f2.add_trace(
                go.Bar(
                    x=kk.musim,
                    y=kk[key],
                    name=fase,
                    marker_color=col
                )
            )

        st.plotly_chart(
            tema(
                f2,
                330,
                title="Rata-rata Anomali Menurut Fase IOD",
                barmode="group"
            ),
            width="stretch"
        )

    # ARUS ARLINDO
    with sub[2]:

        tk = csv(DN / "transpor_ombai_klimatologi.csv")

        f = go.Figure()

        f.add_trace(
            go.Scatter(
                x=tk.bulan,
                y=tk.total_Sv_mean + tk.total_Sv_std,
                line=dict(width=0),
                showlegend=False
            )
        )

        f.add_trace(
            go.Scatter(
                x=tk.bulan,
                y=tk.total_Sv_mean - tk.total_Sv_std,
                fill="tonexty",
                fillcolor="rgba(0,119,182,.18)",
                line=dict(width=0),
                name="± Simpangan baku"
            )
        )

        f.add_trace(
            go.Scatter(
                x=tk.bulan,
                y=tk.total_Sv_mean,
                name="Total",
                line=dict(width=4, color=PAL[0])
            )
        )

        for c_, n_, col in [
            ("lapisan_0_150m_Sv_mean", "0–150 m", PAL[1]),
            ("lapisan_150_700m_Sv_mean", "150–700 m", PAL[2]),
            ("lapisan_700_5000m_Sv_mean", "700–5000 m", PAL[4])
        ]:

            f.add_trace(
                go.Scatter(
                    x=tk.bulan,
                    y=tk[c_],
                    name=n_,
                    line=dict(width=2, dash="dot", color=col)
                )
            )

        f.update_yaxes(title="Transpor (Sv = juta m³/s)")

        st.plotly_chart(
            tema(
                bulan_axis(f),
                430,
                title="Aliran Arlindo di Selat Ombai Menurut Bulan (Positif = ke Barat)"
            ),
            width="stretch"
        )

        baca(
            "Aliran selalu ke barat, kuat saat Desember–Januari "
            "dan lemah sekitar April dan Oktober. Lapisan permukaan "
            "(0–150 m) puncaknya justru di musim timur."
        )

        tr = csv(
            DN / "transpor_ombai_bulanan.csv",
            parse_dates=["tanggal"]
        )

        st.plotly_chart(
            tema(
                px.line(
                    tr,
                    x="tanggal",
                    y="total_Sv",
                    labels={
                        "total_Sv": "Sv",
                        "tanggal": ""
                    }
                ),
                300,
                title="Deret Waktu Bulanan 2005–2024"
            ),
            width="stretch"
        )

    # PASUT
    with sub[3]:

        c = st.columns(2)

        c[0].image(
            str(FIG / "moke/08_spektrum_sst_kotak.png")
        )

        c[1].image(
            str(FIG / "moke/09_komposit_purnama_perbani.png")
        )

        baca(
            "Di Selat Ombai dan Sumba, suhu permukaan naik-turun "
            "mengikuti siklus purnama–perbani (14,8 hari), tanda "
            "adanya pengadukan pasut. Di pantai selatan sinyal ini "
            "tidak tampak."
        )

        az = csv(DA / "M10_rasio_U3_purnama_perbani.csv")

        f = go.Figure(
            go.Bar(
                x=az["lokasi"],
                y=az["a_harmonik_M2S2"],
                marker_color=PAL[1]
            )
        )

        f.update_layout(
            yaxis_title="Rasio U³ Purnama/Perbani (×)",
            xaxis_tickangle=-30
        )

        st.plotly_chart(
            tema(
                f,
                400,
                title="Perbandingan Pengadukan Saat Purnama dan Perbani"
            ),
            width="stretch"
        )

        ue = csv(
            DA / "deret_waktu_U_eq_bulanan_2005_2024.csv",
            parse_dates=["bulan"]
        )

        opsi_ue = [c_ for c_ in ue.columns if c_ != "bulan"]

        pl = st.multiselect(
            "Lokasi Arus Pasut",
            opsi_ue,
            default=[
                o for o in [
                    "Selat Ombai (Alor–Timor)",
                    "Selat Sumba (bagian sempit)"
                ]
                if o in opsi_ue
            ]
        )

        if pl:
            st.plotly_chart(
                tema(
                    px.line(
                        ue,
                        x="bulan",
                        y=pl,
                        labels={
                            "value": "m/s",
                            "bulan": "",
                            "variable": "Lokasi"
                        }
                    ),
                    340,
                    title="Arus Pasut Ekuivalen (U_eq) Bulanan"
                ),
                width="stretch"
            )

    # ANGIN
    with sub[4]:

        SEG = {
            "Sumba_selatan": "Selatan Sumba",
            "Sawu": "Sawu",
            "Timor_selatan": "Selatan Timor"
        }

        kl = csv(
            DR / "klimatologi_Mn_langsung.csv"
        ).melt(
            "bulan",
            var_name="segmen",
            value_name="Mn"
        )

        kl["segmen"] = kl.segmen.map(SEG)

        f = px.line(
            kl,
            x="bulan",
            y="Mn",
            color="segmen",
            markers=True,
            labels={
                "Mn": "Transpor Ekman (m²/s)",
                "bulan": "",
                "segmen": "Wilayah"
            }
        )

        f.add_hline(y=0, line_color="#666")

        st.plotly_chart(
            tema(
                bulan_axis(f),
                400,
                title="Transpor Ekman Pantai Menurut Bulan"
            ),
            width="stretch"
        )

        baca(
            "Di atas nol = menjauhi pantai (upwelling, Mei–Oktober). "
            "Di bawah nol = menuju pantai (Desember–Februari, "
            "downwelling)."
        )

        cf = csv(DR / "komposit_fase_IOD.csv")

        cf = cf[
            (cf.fase.isin(["positif", "netral", "negatif"])) &
            (cf.musim == "SON")
        ].copy()

        cf["segmen"] = cf.segmen.map(SEG)

        f = px.bar(
            cf,
            x="segmen",
            y="rata2_anom",
            color="fase",
            barmode="group",
            color_discrete_map={
                "positif": "#D62828",
                "netral": "#8D99AE",
                "negatif": "#0077B6"
            },
            labels={
                "rata2_anom": "Anomali Mₙ (m²/s)",
                "segmen": "Wilayah",
                "fase": "Fase IOD"
            }
        )

        st.plotly_chart(
            tema(
                f,
                360,
                title="Anomali Transpor Ekman September–November Menurut Fase IOD"
            ),
            width="stretch"
        )

        rg = csv(DR / "regresi_IOD_ENSO.csv")

        rg = rg[
            rg.peubah == "DMI_SON"
        ].assign(
            t=lambda d_: d_.koefisien / d_.galat_baku
        )

        if not rg.empty:
            baca(
                f"Angin ikut berubah saat IOD, tetapi efek lokalnya lemah "
                f"secara statistik: kepekaan terhadap IOD "
                f"{fmt(rg.koefisien.min(),2)}–{fmt(rg.koefisien.max(),2)} "
                f"m²/s per °C dengan |t| hanya "
                f"{fmt(rg.t.abs().min(),1)}–{fmt(rg.t.abs().max(),1)} "
                f"(butuh ≈ 2,1). Pendinginan saat IOD positif jadi tidak "
                f"hanya dijelaskan angin lokal."
            )


# ================================================================
# 10. PREDIKSI VS HASIL
# ================================================================

with tab[3]:

    t = csv(DP / "tabel_prediksi_vs_data.csv")

    st_ = t.status.fillna("")

    n_in = int(
        st_.str.startswith("dalam").sum() +
        st_.eq("cocok").sum()
    )

    n_out = int(st_.str.contains("DI LUAR").sum())

    c = st.columns(3)

    kpi(c[0], "k2", n_in, "Prediksi tepat (dalam rentang / cocok)")
    kpi(c[1], "k3", n_out, "Prediksi meleset (di luar rentang)")
    kpi(
        c[2], "k1", len(t),
        f"Total pembanding ({len(t)-n_in-n_out} tanpa rentang prediksi)"
    )

    st.markdown("")

    baca(
        "Prediksi dikunci sebelum data dianalisis. Hijau = nilai data "
        "jatuh dalam rentang prediksi, merah = di luar rentang. "
        "Bagian yang meleset justru informatif: lihat kolom penjelasan."
    )

    kol = [
        "id", "besaran", "rincian", "prediksi",
        "min", "maks", "satuan", "nilai_data",
        "selisih_data_minus_prediksi", "status", "penjelasan"
    ]

    d = t[[c_ for c_ in kol if c_ in t.columns]].copy()

    if "penjelasan" in d.columns:
        d["penjelasan"] = d.penjelasan.map(bersih)
    if "rincian" in d.columns:
        d["rincian"] = d.rincian.map(bersih)

    d = d.rename(columns={
        "id": "ID",
        "besaran": "Besaran",
        "rincian": "Lokasi/Rincian",
        "prediksi": "Prediksi",
        "min": "Minimum",
        "maks": "Maksimum",
        "satuan": "Satuan",
        "nilai_data": "Hasil Data",
        "selisih_data_minus_prediksi": "Selisih",
        "status": "Status",
        "penjelasan": "Penjelasan"
    })

    d.columns = [judul_kolom(c_) for c_ in d.columns]

    war = lambda v: (
        "background-color:#D8F3DC"
        if str(v).startswith(("dalam", "cocok"))
        else "background-color:#FFD6D6"
        if "DI LUAR" in str(v)
        else ""
    )

    styler = d.style

    if "Status" in d.columns:
        styler = styler.map(war, subset=["Status"])

    styler = (
        styler
        .set_properties(**{"text-align": "right"})
        .set_table_styles([
            {
                "selector": "th",
                "props": [
                    ("text-align", "right"),
                    ("background-color", "#DCEEF2"),
                    ("color", "#124B60"),
                    ("font-weight", "800")
                ]
            }
        ])
    )

    st.dataframe(
        styler,
        hide_index=True,
        height=520,
        width="stretch"
    )

    st.image(
        str(FIG / "prediksi/01_prediksi_vs_data.png")
    )

    st.caption(
        "Prediksi dikunci pada H3 (prediksi/kunci.txt); "
        "rumus dan sumber di prediksi/PREDIKSI_H3.md."
    )


# ================================================================
# 11. UJI KLAIM
# ================================================================

with tab[4]:

    st.markdown("""
    <div class="verdict">
        Klaim:
        <i>“Massa air Arlindo keluar ke Samudra Hindia dengan
        sifat yang sama seperti saat masuk dari Pasifik.”</i>
        <br>
        Putusan:
        <b>SALAH</b> — alirannya tetap ada, tetapi sifat airnya
        berubah di jalan.
    </div>
    """, unsafe_allow_html=True)

    ek = csv(DN / "ekstrem_salinitas.csv")
    kz = csv(DN / "estimasi_kz.csv")

    pa = kz[
        (kz.sumber_data == "Argo") &
        (kz.ekstrem == "S_maks")
    ].iloc[0]

    gb = kz[
        (kz.sumber_data == "GLORYS") &
        (kz.leg == "banda->sawu") &
        (kz.ekstrem == "S_maks")
    ].iloc[0]

    c = st.columns(4)

    kpi(
        c[0], "k1",
        f"{fmt(pa.A_hilir_psu/pa.A_hulu_psu*100,0)} %",
        "Ciri asin Pasifik tersisa di Laut Banda (Argo)"
    )

    kpi(
        c[1], "k3",
        f"{fmt(gb.A_hilir_psu/gb.A_hulu_psu*100,0)} %",
        "Tersisa dari Banda ke Sawu (model)"
    )

    kpi(
        c[2], "k4",
        f"{fmt(gb.Kz_m2_per_s*1e4,1)}×10⁻⁴",
        "Pengadukan vertikal Kz yang diperlukan (m²/s)"
    )

    kpi(
        c[3], "k2",
        f"{fmt(trs.rata2_Sv,1)} Sv",
        "Aliran tetap ke barat"
    )

    st.markdown("")

    a, b = st.columns(2)

    with a:

        f = go.Figure()

        for lab, (A0, A1, col) in {
            "Pasifik → Banda (Argo)": (
                pa.A_hulu_psu, pa.A_hilir_psu, PAL[0]
            ),
            "Banda → Sawu (model)": (
                gb.A_hulu_psu, gb.A_hilir_psu, PAL[1]
            )
        }.items():

            f.add_trace(
                go.Bar(
                    name=lab,
                    x=["Hulu", "Hilir"],
                    y=[A0, A1],
                    marker_color=col
                )
            )

        f.update_layout(
            barmode="group",
            yaxis_title="Tinggi Punuk Salinitas Maksimum (psu)"
        )

        st.plotly_chart(
            tema(f, 380, title="Ciri Khas Asin Air Pasifik Terkikis"),
            width="stretch"
        )

    with b:

        p = csv(DN / "profil_rerata_kotak.csv")

        p = p[p.musim == "semua"]

        nm = {
            "pasifik": "Pasifik (masuk)",
            "banda": "Laut Banda",
            "sawu": "Laut Sawu (keluar)"
        }

        p = p.assign(kotak=p.kotak.map(nm))

        f = px.line(
            p,
            x="sal",
            y="theta",
            color="kotak",
            labels={
                "sal": "Salinitas (psu)",
                "theta": "Suhu Potensial (°C)",
                "kotak": "Wilayah"
            },
            color_discrete_sequence=[PAL[3], PAL[1], PAL[0]]
        )

        st.plotly_chart(
            tema(f, 380, title="Diagram T–S: Sidik Jari Tiap Massa Air"),
            width="stretch"
        )

    baca(
        "Kiri: batang makin pendek ke hilir berarti ciri khas air "
        "Pasifik makin hilang. Kanan: tiga garis seharusnya berimpit "
        "jika sifat air tidak berubah; kenyataannya bergeser."
    )

    st.markdown(
        bersih(teks(ROOT / "dashboard/teks/uji_klaim.md"))
    )

    st.markdown("**Bukti Tambahan: Dasar Laut dan Pasut**")

    lk = csv(DA / "tabel_lokasi_penting.csv")

    tabel(
        lk[[
            "lokasi",
            "h_median_m",
            "U_eq_maks_m_s",
            "log10_h_U3_eq_min",
            "alpha_M2_median",
            "fraksi_kritis_M2_pct",
            "fraksi_superkritis_M2_pct"
        ]].rename(columns={
            "lokasi": "Lokasi",
            "h_median_m": "Kedalaman Median (m)",
            "U_eq_maks_m_s": "Arus Pasut Maksimum (m/s)",
            "log10_h_U3_eq_min": "Log10 h/U³ Minimum",
            "alpha_M2_median": "Alfa M2 Median",
            "fraksi_kritis_M2_pct": "Persentase Hampir Kritis",
            "fraksi_superkritis_M2_pct": "Persentase Superkritis"
        })
    )

    c = st.columns(2)

    c[0].image(str(FIG / "azka/G4_peta_h_U3.png"))
    c[1].image(str(FIG / "azka/G5_peta_alpha_internal_tide_M2.png"))

    st.image(
        str(FIG / "nadila/04_diagram_TS_hulu_hilir.png"),
        caption="Diagram T–S Lengkap dengan Titik Pengamatan Argo"
    )


# ================================================================
# 12. KALKULATOR
# ================================================================

with tab[5]:

    st.markdown(
        "Ubah angka di bawah untuk melihat bagaimana hasilnya berubah. "
        "Nilai awal diambil dari data."
    )

    kz2 = csv(DN / "estimasi_kz.csv")

    kz2 = kz2[
        (kz2.sumber_data == "GLORYS") &
        (kz2.leg == "banda->sawu") &
        (kz2.ekstrem == "S_maks")
    ].iloc[0]

    st.subheader("A. Seberapa Cepat Ciri Asin Air Pasifik Terkikis?")

    a, b, c = st.columns(3)

    Kz = a.number_input(
        "Pengadukan Vertikal Kz (m²/s)",
        min_value=1e-9,
        value=max(float(kz2.Kz_m2_per_s), 1e-9),
        format="%.2e",
        step=1e-5
    )

    tau = b.number_input(
        "Waktu Tempuh (hari)",
        min_value=1.0,
        value=max(float(kz2.tau_hari), 1.0),
        step=5.0
    )

    h = c.number_input(
        "Tebal Lapisan Asin (m)",
        min_value=1.0,
        value=max(float(kz2.h_hulu_m), 1.0),
        step=10.0
    )

    r = np.exp(-Kz * np.pi**2 * tau * 86400 / h**2)

    d1, d2 = st.columns([1, 2])

    d1.metric(
        "Ciri Asin yang Tersisa di Hilir",
        f"{r*100:.0f} %"
    )

    kk = np.linspace(1e-6, 1e-3, 200)

    f = go.Figure(
        go.Scatter(
            x=kk,
            y=np.exp(
                -kk * np.pi**2 * tau * 86400 / h**2
            ) * 100,
            line=dict(width=3, color=PAL[0]),
            name="Kurva"
        )
    )

    f.add_trace(
        go.Scatter(
            x=[Kz],
            y=[r * 100],
            mode="markers",
            marker=dict(size=14, color=PAL[3]),
            name="Nilai Anda"
        )
    )

    f.update_layout(
        xaxis_title="Kz (m²/s)",
        yaxis_title="Tersisa (%)",
        xaxis_type="log"
    )

    d2.plotly_chart(tema(f, 300), width="stretch")

    st.subheader("B. Upwelling Ekman di Pantai Selatan")

    a, b, c = st.columns(3)

    lat = a.number_input(
        "Lintang (°LS)",
        min_value=0.5,
        max_value=30.0,
        value=10.5
    )

    man = manual()

    f0 = 2 * 7.2921e-5 * np.sin(np.deg2rad(lat))

    tau0 = float(man.get("M6") or 0.08) * 1025 * f0

    taux = b.number_input(
        "Tegangan Angin Sejajar Pantai (N/m²)",
        value=round(tau0, 3),
        step=0.01
    )

    c1 = c.number_input(
        "Kecepatan Gelombang Internal c₁ (m/s)",
        min_value=0.1,
        value=2.5,
        step=0.1
    )

    M, R = taux / (1025 * f0), c1 / f0

    k1, k2, k3 = st.columns(3)

    k1.metric("Transpor Ekman (m²/s)", fmt(M, 2))
    k2.metric("Lebar Zona Dingin ≈ Radius Deformasi (km)", fmt(R/1e3, 0))
    k3.metric("Kecepatan Naiknya Air (m/hari)", fmt(M/R*86400, 1))

    st.caption(
        "Tegangan angin awal dihitung balik dari transpor Ekman Juli "
        "(ERA5). c₁ dari Chelton dkk. (1998)."
    )


# ================================================================
# 13. SKENARIO
# ================================================================

with tab[6]:

    st.markdown(teks(ROOT / "dashboard/teks/skenario_h8.md"))

    st.subheader("Simulator Bagaimana Jika?")

    baca(
        "Geser pengaturan di kiri, lalu bandingkan kolom Dasar "
        "dan Skenario. Coba tebak dulu arah perubahannya sebelum "
        "melihat hasil."
    )

    kza = csv(DN / "estimasi_kz.csv")

    kza = kza[
        (kza.sumber_data == "GLORYS") &
        (kza.leg == "banda->sawu") &
        (kza.ekstrem == "S_maks")
    ].iloc[0]

    lk2 = csv(DA / "tabel_lokasi_penting.csv")

    lo = lk2[
        lk2.lokasi.str.contains("Ombai", na=False)
    ].iloc[0]

    man2 = manual()

    M0 = float(man2.get("M6") or 2.5)

    L, R_ = st.columns([1, 2])

    with L:

        dw = st.slider(
            "Angin Sejajar Pantai (% dari Normal; -100 = Nol, di Bawahnya Berbalik Arah)",
            -150, 100, 0, 5
        )

        du = st.slider(
            "Arus Pasut di Selat (% dari Normal)",
            -50, 100, 0, 5
        )

        fk = st.slider(
            "Pengadukan Vertikal Kz (× dari Estimasi)",
            0.1, 4.0, 1.0, 0.1
        )

        ft = st.slider(
            "Waktu Tempuh Banda–Sawu (× dari Hasil)",
            0.3, 3.0, 1.0, 0.1
        )

        c1s = st.slider(
            "Kecepatan Gelombang Internal c₁ (m/s)",
            1.5, 3.5, 2.5, 0.1
        )

    f0 = 2 * 7.2921e-5 * np.sin(np.deg2rad(10.5))

    M1 = M0 * (1 + dw / 100)

    w0 = M0 / (2.5 / f0) * 86400
    w1 = M1 / (c1s / f0) * 86400

    h0 = float(lo.log10_h_U3_eq_min)

    h1 = h0 - 3 * np.log10(max(1 + du / 100, 1e-3))

    Kz0 = float(kza.Kz_m2_per_s)
    tau0 = float(kza.tau_hari)
    hh = float(kza.h_hulu_m)

    s0 = np.exp(
        -Kz0 * np.pi**2 * tau0 * 86400 / hh**2
    ) * 100

    s1 = np.exp(
        -Kz0 * fk * np.pi**2 * tau0 * ft * 86400 / hh**2
    ) * 100

    rows = [
        ("Transpor Ekman, pantai selatan (m²/s)", M0, M1, 2),
        ("Kecepatan air naik (m/hari)", w0, w1, 2),
        ("Log10 h/U³ di Selat Ombai (indeks mixing dasar)", h0, h1, 2),
        ("Ciri asin Pasifik tersisa di hilir (%)", s0, s1, 0)
    ]

    d = pd.DataFrame([
        {
            "Besaran": n,
            "Dasar": fmt(a_, k),
            "Skenario": fmt(b_, k),
            "Perubahan": (
                "▲ " if b_ > a_ + 1e-9
                else "▼ " if b_ < a_ - 1e-9
                else "= "
            ) + (
                f"{fmt((b_ - a_) / abs(a_) * 100, 0)} %"
                if abs(a_) > 1e-9 else ""
            )
        }
        for n, a_, b_, k in rows
    ])

    with R_:

        tabel(d)

        f = go.Figure()

        f.add_trace(
            go.Bar(
                name="Dasar",
                x=["Ekman M", "Air naik w", "Ciri asin (%/100)"],
                y=[M0, w0, s0 / 100],
                marker_color="#8D99AE"
            )
        )

        f.add_trace(
            go.Bar(
                name="Skenario",
                x=["Ekman M", "Air naik w", "Ciri asin (%/100)"],
                y=[M1, w1, s1 / 100],
                marker_color=PAL[1]
            )
        )

        f.update_layout(barmode="group")

        st.plotly_chart(
            tema(f, 330, title="Dasar vs Skenario"),
            width="stretch"
        )

    st.caption(
        "Hubungan yang dipakai: Mₙ ∝ tegangan angin; "
        "w = Mₙ/R dengan R = c₁/f di 10,5 °LS; "
        "h/U³ ∝ U⁻³; sisa asin = exp(−Kz·π²·τ/h²). "
        "Nilai dasar dari data kajian; hubungan ini adalah "
        "penyederhanaan teori."
    )


# ================================================================
# 14. METODE DAN DATA
# ================================================================

with tab[7]:

    st.markdown(teks(ROOT / "dashboard/teks/metode.md"))

    st.subheader("Sumber dan Versi Data")

    for f_, jd in [
        ("metadata_moke.csv", "Suhu Laut dan Klorofil"),
        ("metadata_nadila.csv", "Reanalisis Laut dan Argo")
    ]:

        with st.expander(jd):

            tabel(
                csv(ROOT / "data/metadata" / f_)
            )

    with st.expander("Angin ERA5 (Variabel)"):

        tabel(
            csv(ROOT / "data/metadata/metadata_variabel_raza.csv")
        )

    with st.expander("Kendali Mutu Data Suhu dan Klorofil"):

        tabel(
            csv(DM / "qc_laporan.csv")
        )


# ================================================================
# 15. FOOTER AKHIR DASHBOARD
# ================================================================

st.markdown(html("""
<div class="dashboard-footer">

    <div style="font-size:32px;margin-bottom:10px;">
        🌊
    </div>

    <div style="
        font-size:11px;
        letter-spacing:3px;
        font-weight:700;
        color:#A8DCE4;
        margin-bottom:8px;
    ">
        OCEANOGRAPHIC DATA EXPLORATION
    </div>

    <h3>Selat Ombai & Laut Sawu</h3>

    <p>
        Eksplorasi dinamika oseanografi, kesuburan perairan,
        sirkulasi massa air, dan variabilitas iklim
        di kawasan Indonesia bagian timur.
    </p>

    <div class="footer-line"></div>

    <div style="
        display:flex;
        justify-content:space-between;
        flex-wrap:wrap;
        gap:20px;
    ">

        <div>
            <div style="font-size:11px;color:#A8DCE4;">
                MATA KULIAH
            </div>
            <div style="font-size:15px;font-weight:800;">
                OS3002 – Oseanografi Pantai
            </div>
        </div>

        <div>
            <div style="font-size:11px;color:#A8DCE4;">
                PERIODE KAJIAN
            </div>
            <div style="font-size:15px;font-weight:800;">
                2005–2024
            </div>
        </div>

        <div>
            <div style="font-size:11px;color:#A8DCE4;">
                WILAYAH KAJIAN
            </div>
            <div style="font-size:15px;font-weight:800;">
                Selat Ombai – Laut Sawu – Selat Sumba
            </div>
        </div>

    </div>

    <div class="footer-line"></div>

    <p style="
        font-size:11px;
        text-align:center;
        letter-spacing:1px;
    ">
        OCEAN • CLIMATE • CIRCULATION
        <br><br>
        Dibangun untuk pembelajaran dan eksplorasi
        dinamika oseanografi perairan Indonesia.
    </p>

</div>
"""), unsafe_allow_html=True)
