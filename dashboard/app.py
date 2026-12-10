"""Dashboard: Selat Ombai dan Laut Sawu (2005-2024). Semua angka dibaca dari data/derived."""
import re
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import xarray as xr
import yaml

ROOT = Path(__file__).resolve().parents[1]
DM, DN, DP = ROOT / "data/derived/moke", ROOT / "data/derived/nadila", ROOT / "data/derived/prediksi"
DA, DR, FIG = ROOT / "data/derived/azka", ROOT / "data/derived/raza", ROOT / "figures"
st.set_page_config(page_title="Laut Sawu & Arlindo", page_icon="🌊", layout="wide")

PAL = ["#0077B6", "#F77F00", "#2A9D8F", "#D62828", "#7B2CBF", "#E9C46A", "#00B4D8", "#6A994E"]
NB = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
CSS = """<style>
.block-container{padding-top:1.2rem;max-width:1250px}
.hero{background:linear-gradient(120deg,#023E8A 0%,#0077B6 45%,#00B4D8 80%,#90E0EF 100%);color:#fff;
 padding:28px 34px;border-radius:18px;margin-bottom:14px;box-shadow:0 6px 18px rgba(2,62,138,.25)}
.hero h1{color:#fff;margin:0 0 6px 0;font-size:2.0rem}.hero p{margin:0;font-size:1.02rem;opacity:.95}
.kpi{border-radius:16px;padding:16px 18px;color:#fff;height:100%;box-shadow:0 4px 12px rgba(0,0,0,.12)}
.kpi .v{font-size:2rem;font-weight:800;line-height:1.1}.kpi .l{font-size:.86rem;opacity:.95;margin-top:4px}
.k1{background:linear-gradient(135deg,#0077B6,#00B4D8)}.k2{background:linear-gradient(135deg,#2A9D8F,#80ED99)}
.k3{background:linear-gradient(135deg,#F77F00,#FCBF49)}.k4{background:linear-gradient(135deg,#7B2CBF,#C77DFF)}
.card{background:#fff;border-left:6px solid #0077B6;border-radius:12px;padding:14px 18px;margin:8px 0;
 box-shadow:0 2px 8px rgba(0,0,0,.07)}
.verdict{background:linear-gradient(120deg,#9D0208,#E85D04);color:#fff;border-radius:16px;padding:18px 24px;
 font-size:1.15rem;margin-bottom:12px}.verdict b{font-size:1.9rem}
.read{background:#FFF8E1;border-left:6px solid #F9A825;border-radius:10px;padding:10px 16px;margin:6px 0 16px 0;font-size:.95rem}
.stTabs [data-baseweb="tab-list"]{gap:6px;flex-wrap:wrap}
.stTabs [data-baseweb="tab"]{background:#E6F3FA;border-radius:10px 10px 0 0;padding:8px 14px}
.stTabs [aria-selected="true"]{background:#0077B6;color:#fff!important}
.stTabs [aria-selected="true"] p{color:#fff!important}
</style>"""
st.markdown(CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------- pembaca data
@st.cache_data
def csv(p, **kw):
    return pd.read_csv(p, **kw)


@st.cache_data
def nc(p):
    with xr.open_dataset(p) as d:
        return d.load()


@st.cache_data
def cfg():
    return yaml.safe_load(open(ROOT / "config.yaml", encoding="utf-8"))


def teks(p, bawaan=""):
    p = Path(p)
    return p.read_text(encoding="utf-8") if p.exists() else bawaan


def fmt(x, n=1):
    return f"{x:,.{n}f}".replace(",", "§").replace(".", ",").replace("§", ".")


def bersih(s):
    """Hapus nama orang dari teks sumber agar dashboard bersifat publik."""
    s = str(s)
    for a, b in [(r"transpor Ekman Raza", "transpor Ekman ERA5"), (r"hasil Raza", "hasil analisis angin ERA5"),
                 (r"pasut Azka", "pasut HAMTIDE11a"), (r"\b(Raza|Azka|Moke|Nadila|Nadia)\b", "analisis")]:
        s = re.sub(a, b, s)
    return s


def kpi(col, cls, v, l):
    col.markdown(f'<div class="kpi {cls}"><div class="v">{v}</div><div class="l">{l}</div></div>', unsafe_allow_html=True)


def baca(t):
    st.markdown(f'<div class="read">💡 <b>Cara membaca:</b> {t}</div>', unsafe_allow_html=True)


def tema(f, h=420, **kw):
    f.update_layout(template="plotly_white", colorway=PAL, height=h, margin=dict(l=10, r=10, t=50, b=10),
                    legend=dict(orientation="h", y=-0.2), font=dict(size=13), **kw)
    return f


def bulan_axis(f):
    f.update_xaxes(tickmode="array", tickvals=list(range(1, 13)), ticktext=NB)
    f.add_vrect(x0=5.5, x1=9.5, fillcolor="#00B4D8", opacity=0.12, line_width=0,
                annotation_text="musim timur", annotation_position="top left")
    return f


C = cfg()
KOTAK = {k: v["label"] for k, v in C["kotak"].items()}


def kotak_di_peta(fig):
    for k, v in C["kotak"].items():
        x0, x1, y0, y1 = v["batas"]
        fig.add_shape(type="rect", x0=x0, x1=x1, y0=y0, y1=y1, line=dict(color="#111", width=1.2))
        fig.add_annotation(x=x0, y=y1, text=v["label"], showarrow=False, xanchor="left", yanchor="bottom",
                           font=dict(size=9, color="#111"), bgcolor="rgba(255,255,255,.6)")
    return fig


def peta(da, judul, skala, satuan, zmid=None, h=520, zlog=False):
    z = np.log10(da.values) if zlog else da.values
    f = go.Figure(go.Heatmap(x=da.lon.values, y=da.lat.values, z=z, colorscale=skala, zmid=zmid,
                             colorbar=dict(title=satuan), hovertemplate="%{x:.2f}°BT, %{y:.2f}°<br>%{z:.3f}<extra></extra>"))
    f = kotak_di_peta(f)
    f.update_layout(title=judul, xaxis_title="Bujur (°BT)", yaxis_title="Lintang (°)", yaxis_scaleanchor="x",
                    plot_bgcolor="#BDBDBD", height=h, margin=dict(l=10, r=10, t=50, b=10))
    return f


# ---------------------------------------------------------------- data ringkas untuk kartu
pk = csv(DM / "tabel_puncak_musiman.csv").set_index("kotak")
ko = csv(DM / "tabel_komposit_iod_kotak.csv")
sj = ko[(ko.kotak == "pantai_sel_sumba") & (ko.musim == "JJA")].set_index("variabel")
trs = csv(DN / "transpor_ombai_statistik.csv").iloc[0]
kor = csv(DM / "korelasi_dmi_kotak.csv")

st.markdown("""<div class="hero"><h1>🌊 Laut Sawu & Arlindo: kapan subur, dan apakah air berubah di jalan?</h1>
<p>Selat Ombai · Laut Sawu · Selat Sumba (119–126 °BT, 8–11 °LS) · data satelit, reanalisis, dan pengamatan 2005–2024</p></div>""",
            unsafe_allow_html=True)
tab = st.tabs(["🏠 Ringkasan", "🗺️ Peta", "📈 Deret waktu", "🎯 Prediksi vs hasil", "⚖️ Uji klaim",
               "🧮 Kalkulator", "🧪 Skenario", "📚 Metode & data"])

# ================================================================ 1 ringkasan
with tab[0]:
    c = st.columns(4)
    kpi(c[0], "k1", f"{NB[int(pk.loc['pantai_sel_sumba','bulan_chl_maks'])-1]}", "bulan paling subur (klorofil puncak)")
    kpi(c[1], "k2", f"{fmt(pk.loc['pantai_sel_sumba','rasio_chl_maks_min'],1)}×", "klorofil puncak vs terendah, selatan Sumba")
    kpi(c[2], "k3", f"{fmt(sj.loc['sst','anom_IODpos'],2)} °C", "anomali suhu laut saat IOD positif (Jun–Agu, selatan Sumba)")
    kpi(c[3], "k4", f"{fmt(trs.rata2_Sv,1)} Sv", "aliran Arlindo di Selat Ombai (ke barat)")
    st.markdown("")
    a, b = st.columns([1.1, 1])
    with a:
        st.markdown(teks(ROOT / "dashboard/teks/ringkasan_stakeholder.md"))
    with b:
        kl = csv(DM / "klimatologi_kotak.csv")
        f = go.Figure()
        for k_, col in [("pantai_sel_sumba", PAL[0]), ("selat_sumba", PAL[1]), ("selat_ombai", PAL[2])]:
            f.add_trace(go.Scatter(x=kl.bulan, y=kl[f"chl_{k_}"], name=KOTAK[k_], line=dict(width=3, color=col)))
        f.update_yaxes(title="Klorofil-a (mg/m³)")
        st.plotly_chart(tema(bulan_axis(f), 380, title="Kapan laut subur? Klorofil per bulan"), width="stretch")
        baca("Semakin tinggi garis, semakin banyak plankton. Bidang biru = musim timur (Juni–September), "
             "saat angin memicu upwelling dan air dingin kaya zat hara naik ke permukaan.")

# ================================================================ 2 peta
with tab[1]:
    sub = st.tabs(["Suhu & klorofil", "Pasut & mixing", "Angin & Ekman"])
    with sub[0]:
        c1, c2, c3 = st.columns(3)
        var = c1.selectbox("Apa yang ditampilkan?", ["Suhu laut (SST)", "Klorofil-a", "Anomali suhu", "Anomali klorofil"])
        mode = c2.radio("Waktu", ["Rata-rata tiap bulan (20 tahun)", "Satu bulan tertentu"])
        klim_mode = mode.startswith("Rata")
        if var == "Suhu laut (SST)":
            ds = nc(DM / ("ostia_klimatologi.nc" if klim_mode else "ostia_bulanan.nc"))["sst_klim_bulanan" if klim_mode else "sst"]
            skala, sat, zl, zm = "RdYlBu_r", "°C", False, None
        elif var == "Klorofil-a":
            ds = nc(DM / ("klorofil_klimatologi.nc" if klim_mode else "klorofil_bulanan.nc"))["chl_klim_bulanan" if klim_mode else "chl"]
            skala, sat, zl, zm = "YlGn", "log10 mg/m³", True, None
        elif var == "Anomali suhu":
            ds, skala, sat, zl, zm, klim_mode = nc(DM / "ostia_anomali.nc")["sst_anom"], "RdBu_r", "°C", False, 0, False
        else:
            ds, skala, sat, zl, zm, klim_mode = nc(DM / "klorofil_anomali.nc")["log10chl_anom"], "BrBG", "log10", False, 0, False
        if klim_mode:
            m = c3.select_slider("Bulan", list(range(1, 13)), value=8, format_func=lambda i: NB[i - 1])
            da, jd = ds.sel(month=m), f"{var}: rata-rata {NB[m-1]} 2005–2024"
        else:
            w = list(pd.to_datetime(ds.time.values))
            t = c3.select_slider("Bulan", w, value=w[-5], format_func=lambda x: x.strftime("%b %Y"))
            da, jd = ds.sel(time=t), f"{var}: {t:%B %Y}"
        st.plotly_chart(peta(da, jd, skala, sat, zm, zlog=zl), width="stretch")
        baca("Geser bulan ke Agustus: perairan selatan Sumba–Sawu menjadi biru (dingin) dan hijau pekat (subur). "
             "Anomali = selisih dari rata-rata bulan yang sama; merah = lebih hangat/kurang subur dari biasa pada peta suhu. "
             "Kotak hitam = area yang dianalisis di tab lain.")
        st.caption("Sumber: CMEMS OSTIA L4 (SST) dan CMEMS Ocean Colour L4 gap-free (klorofil).")
    with sub[1]:
        g = nc(DA / "grid_h_U3_sawu_0125deg.nc")
        opsi = {"log10 h/U³ (indeks mixing dasar)": "log10_h_U3_eq", "Arus pasut M2 (m/s)": "U_M2", "Kedalaman (m)": "h"}
        pil = st.selectbox("Besaran", list(opsi))
        st.plotly_chart(peta(g[opsi[pil]], pil, "Viridis", "", h=480), width="stretch")
        baca("log10(h/U³) kecil (<2) berarti pasut mampu mengaduk seluruh kolom air. Di Selat Ombai dan Sumba nilainya sekitar 5–6 (minimum 4,7), "
             "jauh di atas ambang: gesekan dasar saja tidak cukup, pengadukan datang dari gelombang internal (internal tide).")
        c = st.columns(2)
        c[0].image(str(FIG / "azka/G1_peta_batimetri_penampang.png"), caption="Batimetri dan penampang selat")
        c[1].image(str(FIG / "azka/G3_peta_arus_pasut.png"), caption="Arus pasut M2")
        st.caption("Sumber: ETOPO 2022 (batimetri), HAMTIDE11a (arus pasut).")
    with sub[2]:
        c = st.columns(2)
        c[0].image(str(FIG / "raza/peta_transpor_Ekman.png"), caption="Transpor Ekman")
        c[1].image(str(FIG / "raza/peta_Ekman_pumping.png"), caption="Ekman pumping")
        baca("Transpor Ekman positif = air permukaan terdorong menjauhi pantai sehingga air dalam naik (upwelling). "
             "Terkuat Juni–Juli di selatan Sumba, Sawu, dan Timor.")
        st.caption("Sumber: ERA5 (ECMWF), tegangan angin bulanan 0,25°.")

# ================================================================ 3 deret waktu
with tab[2]:
    sub = st.tabs(["🐟 Kesuburan", "🌡️ Pengaruh IOD", "🌊 Arus Arlindo", "🌙 Pasut", "💨 Angin"])
    with sub[0]:
        k = st.multiselect("Lokasi", list(KOTAK), default=["pantai_sel_sumba", "selat_sumba", "sawu_tengah"], format_func=KOTAK.get)
        bul = csv(DM / "bulanan_kotak.csv", parse_dates=["bulan"])
        for v, jd, sat in [("sst", "Suhu laut bulanan", "°C"), ("chl", "Klorofil-a bulanan", "mg/m³")]:
            d = bul.melt("bulan", [f"{v}_{x}" for x in k], "lokasi")
            d["lokasi"] = d.lokasi.str.replace(f"{v}_", "").map(KOTAK)
            f = px.line(d, x="bulan", y="value", color="lokasi", log_y=(v == "chl"), labels={"value": sat, "bulan": ""})
            st.plotly_chart(tema(f, 340, title=jd), width="stretch")
        baca("Suhu turun dan klorofil naik tiap pertengahan tahun (musim timur). Klorofil memakai skala log: "
             "selisih satu garis kisi berarti beberapa kali lipat.")
        st.dataframe(pk[["label", "bulan_sst_min", "sst_min_C", "amplitudo_sst_C", "bulan_chl_maks", "chl_maks", "rasio_chl_maks_min"]]
                     .rename(columns={"label": "Lokasi", "bulan_sst_min": "Bulan terdingin", "sst_min_C": "SST min (°C)",
                                      "amplitudo_sst_C": "Amplitudo (°C)", "bulan_chl_maks": "Bulan klorofil puncak",
                                      "chl_maks": "Klorofil puncak (mg/m³)", "rasio_chl_maks_min": "Puncak/terendah (×)"}),
                     hide_index=True)
    with sub[1]:
        iy = csv(DM / "iod_years.csv")
        c = st.columns(2)
        lok = c[0].selectbox("Lokasi", list(KOTAK), index=3, format_func=KOTAK.get)
        vv = c[1].radio("Variabel", ["Suhu laut", "Klorofil-a"], horizontal=True)
        v = "sst" if vv == "Suhu laut" else "chl"
        bul = csv(DM / "bulanan_kotak.csv", parse_dates=["bulan"])
        s = bul[[("sst_" if v == "sst" else "chl_") + lok, "bulan"]].copy()
        s.columns = ["x", "bulan"]
        s = s[s.bulan.dt.month.isin([9, 10, 11])].groupby(s.bulan.dt.year).x.mean()
        s = np.log10(s) if v == "chl" else s
        an = (s - s.mean()).rename("anom").reset_index().rename(columns={"bulan": "tahun"})
        d = an.merge(iy, on="tahun")
        f = px.scatter(d, x="dmi_son", y="anom", color="kelas_iod", text="tahun",
                       color_discrete_map={"IOD+": "#D62828", "IOD-": "#0077B6", "netral": "#8D99AE"},
                       labels={"dmi_son": "Indeks IOD (DMI, Sep–Nov, °C)", "anom": "Anomali Sep–Nov " + ("(°C)" if v == "sst" else "(log10)"),
                               "kelas_iod": "Fase IOD"})
        f.update_traces(textposition="top center", marker=dict(size=11))
        p = np.polyfit(d.dmi_son, d.anom, 1)
        xs = np.array([d.dmi_son.min(), d.dmi_son.max()])
        f.add_trace(go.Scatter(x=xs, y=np.polyval(p, xs), mode="lines", line=dict(color="#333", dash="dash"), name="tren"))
        r = np.corrcoef(d.dmi_son, d.anom)[0, 1]
        st.plotly_chart(tema(f, 460, title=f"{KOTAK[lok]}: {vv.lower()} vs indeks IOD (r = {fmt(r,2)}, 20 tahun)"), width="stretch")
        baca("Tiap titik adalah satu tahun. Titik merah (IOD positif) cenderung di kiri atas/bawah sesuai variabel: "
             "laut lebih dingin dan lebih subur. Keempat tahun IOD positif juga tahun El Niño, jadi dua pengaruh itu belum bisa dipisahkan.")
        kk = ko[(ko.variabel == v) & (ko.kotak == lok)]
        f2 = go.Figure()
        for fase, col, key in [("IOD+", "#D62828", "anom_IODpos"), ("netral", "#8D99AE", "anom_netral"), ("IOD−", "#0077B6", "anom_IODneg")]:
            f2.add_trace(go.Bar(x=kk.musim, y=kk[key], name=fase, marker_color=col))
        st.plotly_chart(tema(f2, 330, title="Rata-rata anomali menurut fase IOD", barmode="group"), width="stretch")
    with sub[2]:
        tk = csv(DN / "transpor_ombai_klimatologi.csv")
        f = go.Figure()
        f.add_trace(go.Scatter(x=tk.bulan, y=tk.total_Sv_mean + tk.total_Sv_std, line=dict(width=0), showlegend=False))
        f.add_trace(go.Scatter(x=tk.bulan, y=tk.total_Sv_mean - tk.total_Sv_std, fill="tonexty", fillcolor="rgba(0,119,182,.18)",
                               line=dict(width=0), name="± simpangan baku"))
        f.add_trace(go.Scatter(x=tk.bulan, y=tk.total_Sv_mean, name="Total", line=dict(width=4, color=PAL[0])))
        for c_, n_, col in [("lapisan_0_150m_Sv_mean", "0–150 m", PAL[1]), ("lapisan_150_700m_Sv_mean", "150–700 m", PAL[2]),
                            ("lapisan_700_5000m_Sv_mean", "700–5000 m", PAL[4])]:
            f.add_trace(go.Scatter(x=tk.bulan, y=tk[c_], name=n_, line=dict(width=2, dash="dot", color=col)))
        f.update_yaxes(title="Transpor (Sv = juta m³/s)")
        st.plotly_chart(tema(bulan_axis(f), 430, title="Aliran Arlindo di Selat Ombai menurut bulan (positif = ke barat)"), width="stretch")
        baca("Aliran selalu ke barat, kuat saat Desember–Januari dan lemah sekitar April dan Oktober. Lapisan permukaan "
             "(0–150 m) puncaknya justru di musim timur.")
        tr = csv(DN / "transpor_ombai_bulanan.csv", parse_dates=["tanggal"])
        st.plotly_chart(tema(px.line(tr, x="tanggal", y="total_Sv", labels={"total_Sv": "Sv", "tanggal": ""}), 300,
                             title="Deret waktu bulanan 2005–2024"), width="stretch")
    with sub[3]:
        c = st.columns(2)
        c[0].image(str(FIG / "moke/08_spektrum_sst_kotak.png"))
        c[1].image(str(FIG / "moke/09_komposit_purnama_perbani.png"))
        baca("Di Selat Ombai dan Sumba, suhu permukaan naik-turun mengikuti siklus purnama–perbani (14,8 hari), "
             "tanda adanya pengadukan pasut. Di pantai selatan sinyal ini tidak tampak.")
        az = csv(DA / "M10_rasio_U3_purnama_perbani.csv")
        f = go.Figure(go.Bar(x=az["lokasi"], y=az["a_harmonik_M2S2"], marker_color=PAL[1]))
        f.update_layout(yaxis_title="Rasio U³ purnama/perbani (×)", xaxis_tickangle=-30)
        st.plotly_chart(tema(f, 400, title="Seberapa lebih kuat pengadukan saat purnama dibanding perbani"), width="stretch")
        ue = csv(DA / "deret_waktu_U_eq_bulanan_2005_2024.csv", parse_dates=["bulan"])
        pl = st.multiselect("Lokasi arus pasut", [c for c in ue.columns if c != "bulan"],
                            default=["Selat Ombai (Alor–Timor)", "Selat Sumba (bagian sempit)"])
        if pl:
            st.plotly_chart(tema(px.line(ue, x="bulan", y=pl, labels={"value": "m/s", "bulan": "", "variable": ""}), 340,
                                 title="Arus pasut ekuivalen (U_eq) bulanan"), width="stretch")
    with sub[4]:
        SEG = {"Sumba_selatan": "Selatan Sumba", "Sawu": "Sawu", "Timor_selatan": "Selatan Timor"}
        kl = csv(DR / "klimatologi_Mn_langsung.csv").melt("bulan", var_name="segmen", value_name="Mn")
        kl["segmen"] = kl.segmen.map(SEG)
        f = px.line(kl, x="bulan", y="Mn", color="segmen", markers=True, labels={"Mn": "Transpor Ekman (m²/s)", "bulan": ""})
        f.add_hline(y=0, line_color="#666")
        st.plotly_chart(tema(bulan_axis(f), 400, title="Transpor Ekman pantai menurut bulan"), width="stretch")
        baca("Di atas nol = menjauhi pantai (upwelling, Mei–Oktober). Di bawah nol = menuju pantai (Desember–Februari, "
             "downwelling).")
        cf = csv(DR / "komposit_fase_IOD.csv")
        cf = cf[(cf.fase.isin(["positif", "netral", "negatif"])) & (cf.musim == "SON")]
        cf["segmen"] = cf.segmen.map(SEG)
        f = px.bar(cf, x="segmen", y="rata2_anom", color="fase", barmode="group",
                   color_discrete_map={"positif": "#D62828", "netral": "#8D99AE", "negatif": "#0077B6"},
                   labels={"rata2_anom": "Anomali Mₙ (m²/s)", "segmen": ""})
        st.plotly_chart(tema(f, 360, title="Anomali transpor Ekman Sep–Nov menurut fase IOD"), width="stretch")
        rg = csv(DR / "regresi_IOD_ENSO.csv")
        rg = rg[rg.peubah == "DMI_SON"].assign(t=lambda d: d.koefisien / d.galat_baku)
        baca(f"Angin ikut berubah saat IOD, tetapi efek lokalnya lemah secara statistik: kepekaan terhadap IOD "
             f"{fmt(rg.koefisien.min(),2)}–{fmt(rg.koefisien.max(),2)} m²/s per °C dengan |t| hanya "
             f"{fmt(rg.t.abs().min(),1)}–{fmt(rg.t.abs().max(),1)} (butuh ≈ 2,1). Pendinginan saat IOD positif jadi tidak hanya "
             f"dijelaskan angin lokal.")

# ================================================================ 4 prediksi vs hasil
with tab[3]:
    t = csv(DP / "tabel_prediksi_vs_data.csv")
    st_ = t.status.fillna("")
    n_in, n_out = int(st_.str.startswith("dalam").sum() + st_.eq("cocok").sum()), int(st_.str.contains("DI LUAR").sum())
    c = st.columns(3)
    kpi(c[0], "k2", n_in, "prediksi tepat (dalam rentang / cocok)")
    kpi(c[1], "k3", n_out, "prediksi meleset (di luar rentang)")
    kpi(c[2], "k1", len(t), f"total pembanding ({len(t)-n_in-n_out} tanpa rentang prediksi)")
    st.markdown("")
    baca("Prediksi dikunci sebelum data dianalisis. Hijau = nilai data jatuh dalam rentang prediksi, merah = di luar rentang. "
         "Bagian yang meleset justru informatif: lihat kolom penjelasan.")
    kol = ["id", "besaran", "rincian", "prediksi", "min", "maks", "satuan", "nilai_data", "selisih_data_minus_prediksi", "status", "penjelasan"]
    d = t[[c_ for c_ in kol if c_ in t.columns]].copy()
    d["penjelasan"] = d.penjelasan.map(bersih)
    d["rincian"] = d.rincian.map(bersih)
    d = d.rename(columns={"besaran": "Besaran", "rincian": "Lokasi/rincian", "prediksi": "Prediksi", "nilai_data": "Hasil data",
                          "selisih_data_minus_prediksi": "Selisih", "status": "Status", "penjelasan": "Penjelasan"})
    war = lambda v: ("background-color:#D8F3DC" if str(v).startswith(("dalam", "cocok")) else
                     "background-color:#FFD6D6" if "DI LUAR" in str(v) else "")
    st.dataframe(d.style.map(war, subset=["Status"]), hide_index=True, height=520)
    st.image(str(FIG / "prediksi/01_prediksi_vs_data.png"))
    st.caption("Prediksi dikunci pada H3 (prediksi/kunci.txt); rumus dan sumber di prediksi/PREDIKSI_H3.md.")

# ================================================================ 5 uji klaim
with tab[4]:
    st.markdown('<div class="verdict">Klaim: <i>“Massa air Arlindo keluar ke Samudra Hindia dengan sifat yang sama seperti saat masuk dari Pasifik.”</i><br>'
                'Putusan: <b>SALAH</b> — alirannya tetap ada, tetapi sifat airnya berubah di jalan.</div>', unsafe_allow_html=True)
    ek = csv(DN / "ekstrem_salinitas.csv")
    kz = csv(DN / "estimasi_kz.csv")
    pa = kz[(kz.sumber_data == "Argo") & (kz.ekstrem == "S_maks")].iloc[0]
    gb = kz[(kz.sumber_data == "GLORYS") & (kz.leg == "banda->sawu") & (kz.ekstrem == "S_maks")].iloc[0]
    c = st.columns(4)
    kpi(c[0], "k1", f"{fmt(pa.A_hilir_psu/pa.A_hulu_psu*100,0)} %", "ciri asin Pasifik tersisa di Laut Banda (Argo)")
    kpi(c[1], "k3", f"{fmt(gb.A_hilir_psu/gb.A_hulu_psu*100,0)} %", "tersisa dari Banda ke Sawu (model)")
    kpi(c[2], "k4", f"{fmt(gb.Kz_m2_per_s*1e4,1)}×10⁻⁴", "pengadukan vertikal Kz yang diperlukan (m²/s)")
    kpi(c[3], "k2", f"{fmt(trs.rata2_Sv,1)} Sv", "aliran tetap ke barat")
    st.markdown("")
    a, b = st.columns(2)
    with a:
        f = go.Figure()
        for lab, (A0, A1, col) in {"Pasifik → Banda (Argo)": (pa.A_hulu_psu, pa.A_hilir_psu, PAL[0]),
                                   "Banda → Sawu (model)": (gb.A_hulu_psu, gb.A_hilir_psu, PAL[1])}.items():
            f.add_trace(go.Bar(name=lab, x=["Hulu", "Hilir"], y=[A0, A1], marker_color=col))
        f.update_layout(barmode="group", yaxis_title="Tinggi punuk salinitas maksimum (psu)")
        st.plotly_chart(tema(f, 380, title="Ciri khas asin air Pasifik terkikis"), width="stretch")
    with b:
        p = csv(DN / "profil_rerata_kotak.csv")
        p = p[p.musim == "semua"]
        nm = {"pasifik": "Pasifik (masuk)", "banda": "Laut Banda", "sawu": "Laut Sawu (keluar)"}
        p = p.assign(kotak=p.kotak.map(nm))
        f = px.line(p, x="sal", y="theta", color="kotak", labels={"sal": "Salinitas (psu)", "theta": "Suhu potensial (°C)", "kotak": ""},
                    color_discrete_sequence=[PAL[3], PAL[1], PAL[0]])
        st.plotly_chart(tema(f, 380, title="Diagram T–S: sidik jari tiap massa air"), width="stretch")
    baca("Kiri: batang makin pendek ke hilir berarti ciri khas air Pasifik makin hilang. Kanan: tiga garis seharusnya berimpit "
         "jika sifat air tidak berubah; kenyataannya bergeser.")
    st.markdown(bersih(teks(ROOT / "dashboard/teks/uji_klaim.md")))
    st.markdown("**Bukti tambahan: dasar laut dan pasut**")
    lk = csv(DA / "tabel_lokasi_penting.csv")
    st.dataframe(lk[["lokasi", "h_median_m", "U_eq_maks_m_s", "log10_h_U3_eq_min", "alpha_M2_median",
                     "fraksi_kritis_M2_pct", "fraksi_superkritis_M2_pct"]].rename(columns={
        "lokasi": "Lokasi", "h_median_m": "Kedalaman median (m)", "U_eq_maks_m_s": "Arus pasut maks (m/s)",
        "log10_h_U3_eq_min": "log10 h/U³ min", "alpha_M2_median": "α M2 median",
        "fraksi_kritis_M2_pct": "% hampir kritis", "fraksi_superkritis_M2_pct": "% superkritis"}), hide_index=True)
    c = st.columns(2)
    c[0].image(str(FIG / "azka/G4_peta_h_U3.png"))
    c[1].image(str(FIG / "azka/G5_peta_alpha_internal_tide_M2.png"))
    st.image(str(FIG / "nadila/04_diagram_TS_hulu_hilir.png"), caption="Diagram T–S lengkap dengan titik pengamatan Argo")

# ================================================================ 6 kalkulator
with tab[5]:
    st.markdown("Ubah angka di bawah untuk melihat bagaimana hasilnya berubah. Nilai awal diambil dari data.")
    kz2 = csv(DN / "estimasi_kz.csv")
    kz2 = kz2[(kz2.sumber_data == "GLORYS") & (kz2.leg == "banda->sawu") & (kz2.ekstrem == "S_maks")].iloc[0]
    st.subheader("A. Seberapa cepat ciri asin air Pasifik terkikis?")
    a, b, c = st.columns(3)
    Kz = a.number_input("Pengadukan vertikal Kz (m²/s)", value=float(kz2.Kz_m2_per_s), format="%.2e", step=1e-5)
    tau = b.number_input("Waktu tempuh (hari)", value=float(kz2.tau_hari), step=5.0)
    h = c.number_input("Tebal lapisan asin (m)", value=float(kz2.h_hulu_m), step=10.0)
    r = np.exp(-Kz * np.pi ** 2 * tau * 86400 / h ** 2)
    d1, d2 = st.columns([1, 2])
    d1.metric("Ciri asin yang tersisa di hilir", f"{r*100:.0f} %")
    kk = np.linspace(1e-6, 1e-3, 200)
    f = go.Figure(go.Scatter(x=kk, y=np.exp(-kk * np.pi ** 2 * tau * 86400 / h ** 2) * 100, line=dict(width=3, color=PAL[0])))
    f.add_trace(go.Scatter(x=[Kz], y=[r * 100], mode="markers", marker=dict(size=14, color=PAL[3]), name="nilai Anda"))
    f.update_layout(xaxis_title="Kz (m²/s)", yaxis_title="Tersisa (%)", xaxis_type="log")
    d2.plotly_chart(tema(f, 300), width="stretch")
    st.subheader("B. Upwelling Ekman di pantai selatan")
    a, b, c = st.columns(3)
    lat = a.number_input("Lintang (°LS)", value=10.5)
    man = yaml.safe_load(open(ROOT / "prediksi/data_manual.yaml", encoding="utf-8")) or {}
    f0 = 2 * 7.2921e-5 * np.sin(np.deg2rad(lat))
    tau0 = float(man.get("M6") or 0.08) * 1025 * f0
    taux = b.number_input("Tegangan angin sejajar pantai (N/m²)", value=round(tau0, 3), step=0.01)
    c1 = c.number_input("Kecepatan gelombang internal c₁ (m/s)", value=2.5, step=0.1)
    M, R = taux / (1025 * f0), c1 / f0
    k1, k2, k3 = st.columns(3)
    k1.metric("Transpor Ekman (m²/s)", fmt(M, 2))
    k2.metric("Lebar zona dingin ≈ radius deformasi (km)", fmt(R / 1e3, 0))
    k3.metric("Kecepatan naiknya air (m/hari)", fmt(M / R * 86400, 1))
    st.caption("Tegangan angin awal dihitung balik dari transpor Ekman Juli (ERA5). c₁ dari Chelton dkk. (1998).")

# ================================================================ 7 skenario
with tab[6]:
    st.markdown(teks(ROOT / "dashboard/teks/skenario_h8.md"))
    st.subheader("Simulator “bagaimana jika”")
    baca("Geser pengaturan di kiri, lalu bandingkan kolom Dasar dan Skenario. Coba tebak dulu arah perubahannya sebelum melihat hasil.")
    kza = csv(DN / "estimasi_kz.csv")
    kza = kza[(kza.sumber_data == "GLORYS") & (kza.leg == "banda->sawu") & (kza.ekstrem == "S_maks")].iloc[0]
    lk2 = csv(DA / "tabel_lokasi_penting.csv")
    lo = lk2[lk2.lokasi.str.contains("Ombai")].iloc[0]
    man2 = yaml.safe_load(open(ROOT / "prediksi/data_manual.yaml", encoding="utf-8")) or {}
    M0 = float(man2.get("M6") or 2.5)
    L, R_ = st.columns([1, 2])
    with L:
        dw = st.slider("Angin sejajar pantai (% dari normal; -100 = nol, di bawahnya berbalik arah)", -150, 100, 0, 5)
        du = st.slider("Arus pasut di selat (% dari normal)", -50, 100, 0, 5)
        fk = st.slider("Pengadukan vertikal Kz (× dari estimasi)", 0.1, 4.0, 1.0, 0.1)
        ft = st.slider("Waktu tempuh Banda→Sawu (× dari hasil)", 0.3, 3.0, 1.0, 0.1)
        c1s = st.slider("Kecepatan gelombang internal c₁ (m/s)", 1.5, 3.5, 2.5, 0.1)
    f0 = 2 * 7.2921e-5 * np.sin(np.deg2rad(10.5))
    M1 = M0 * (1 + dw / 100)
    w0, w1 = M0 / (2.5 / f0) * 86400, M1 / (c1s / f0) * 86400
    h0 = float(lo.log10_h_U3_eq_min)
    h1 = h0 - 3 * np.log10(max(1 + du / 100, 1e-3))
    Kz0, tau0 = float(kza.Kz_m2_per_s), float(kza.tau_hari)
    hh = float(kza.h_hulu_m)
    s0 = np.exp(-Kz0 * np.pi ** 2 * tau0 * 86400 / hh ** 2) * 100
    s1 = np.exp(-Kz0 * fk * np.pi ** 2 * tau0 * ft * 86400 / hh ** 2) * 100
    rows = [("Transpor Ekman, pantai selatan (m²/s)", M0, M1, 2),
            ("Kecepatan air naik (m/hari)", w0, w1, 2),
            ("log10 h/U³ di Selat Ombai (indeks mixing dasar)", h0, h1, 2),
            ("Ciri asin Pasifik tersisa di hilir (%)", s0, s1, 0)]
    d = pd.DataFrame([{"Besaran": n, "Dasar": fmt(a_, k), "Skenario": fmt(b_, k),
                       "Perubahan": ("▲ " if b_ > a_ + 1e-9 else "▼ " if b_ < a_ - 1e-9 else "= ") +
                                    (f"{fmt((b_ - a_) / abs(a_) * 100, 0)} %" if abs(a_) > 1e-9 else "")}
                      for n, a_, b_, k in rows for n_ in [n]]).rename(columns={})
    d["Besaran"] = [r[0] for r in rows]
    with R_:
        st.dataframe(d, hide_index=True)
        f = go.Figure()
        f.add_trace(go.Bar(name="Dasar", x=["Ekman M", "Air naik w", "Ciri asin (%/100)"], y=[M0, w0, s0 / 100], marker_color="#8D99AE"))
        f.add_trace(go.Bar(name="Skenario", x=["Ekman M", "Air naik w", "Ciri asin (%/100)"], y=[M1, w1, s1 / 100], marker_color=PAL[1]))
        f.update_layout(barmode="group")
        st.plotly_chart(tema(f, 330, title="Dasar vs skenario"), width="stretch")
    st.caption("Hubungan yang dipakai: Mₙ ∝ tegangan angin; w = Mₙ/R dengan R = c₁/f di 10,5 °LS; h/U³ ∝ U⁻³; "
               "sisa asin = exp(−Kz·π²·τ/h²). Nilai dasar dari data kajian; hubungan ini adalah penyederhanaan teori.")

# ================================================================ 8 metode & data
with tab[7]:
    st.markdown(teks(ROOT / "dashboard/teks/metode.md"))
    st.subheader("Sumber dan versi data")
    for f_, jd in [("metadata_moke.csv", "Suhu laut dan klorofil"), ("metadata_nadila.csv", "Reanalisis laut dan Argo")]:
        with st.expander(jd):
            st.dataframe(csv(ROOT / "data/metadata" / f_), hide_index=True)
    with st.expander("Angin ERA5 (variabel)"):
        st.dataframe(csv(ROOT / "data/metadata/metadata_variabel_raza.csv"), hide_index=True)
    with st.expander("Kendali mutu data suhu dan klorofil"):
        st.dataframe(csv(DM / "qc_laporan.csv"), hide_index=True)
