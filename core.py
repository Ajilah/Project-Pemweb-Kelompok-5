from pathlib import Path

import pandas as pd
import streamlit as st

AKSEN, MUDA, NETRAL, TEKS, PUDAR = "#0F766E", "#7FBFB8", "#B8C0C8", "#16202A", "#5B6773"
SKALA = [AKSEN, MUDA, NETRAL]
WARNA_TAHUN = {"2015": "#C5CDD3", "2016": "#8FA3AF", "2017": "#5EB1A9", "2018": AKSEN}
BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
KODE = dict(p.split(":") for p in (
    "Alabama:AL,Arizona:AZ,Arkansas:AR,California:CA,Colorado:CO,Connecticut:CT,Delaware:DE,"
    "District of Columbia:DC,Florida:FL,Georgia:GA,Idaho:ID,Illinois:IL,Indiana:IN,Iowa:IA,"
    "Kansas:KS,Kentucky:KY,Louisiana:LA,Maine:ME,Maryland:MD,Massachusetts:MA,Michigan:MI,"
    "Minnesota:MN,Mississippi:MS,Missouri:MO,Montana:MT,Nebraska:NE,Nevada:NV,"
    "New Hampshire:NH,New Jersey:NJ,New Mexico:NM,New York:NY,North Carolina:NC,"
    "North Dakota:ND,Ohio:OH,Oklahoma:OK,Oregon:OR,Pennsylvania:PA,Rhode Island:RI,"
    "South Carolina:SC,South Dakota:SD,Tennessee:TN,Texas:TX,Utah:UT,Vermont:VT,Virginia:VA,"
    "Washington:WA,West Virginia:WV,Wisconsin:WI,Wyoming:WY").split(","))


@st.cache_data(show_spinner=False)
def muat_data() -> pd.DataFrame:
    df = pd.read_csv(Path(__file__).parent / "superstore.csv", encoding="latin-1")
    df.columns = df.columns.str.strip().str.replace(" ", "_").str.replace("-", "_")
    for k in ("Order_Date", "Ship_Date"):
        df[k] = pd.to_datetime(df[k], dayfirst=True, errors="coerce")
    df = df.dropna(subset=["Order_Date", "Ship_Date"]).drop_duplicates()
    df.loc[df["Postal_Code"].isna() & (df["City"] == "Burlington"), "Postal_Code"] = 5401
    df["Postal_Code"] = df["Postal_Code"].astype("Int64").astype(str).str.zfill(5)
    df["Tahun"] = df["Order_Date"].dt.year
    df["Bulan_No"] = df["Order_Date"].dt.month
    df["Bulan"] = df["Order_Date"].dt.to_period("M").dt.to_timestamp()
    df["Hari"] = df["Order_Date"].dt.dayofweek
    df["Lama_Kirim"] = (df["Ship_Date"] - df["Order_Date"]).dt.days
    df["Kode_State"] = df["State"].map(KODE)
    return df


def filter_sidebar(data):
    """Filter global; hasilnya dipakai semua halaman."""
    st.sidebar.markdown('<div class="brand"><div class="logo">S</div><div><b>Superstore</b><span>Analytics 2015–2018</span></div></div>', unsafe_allow_html=True)
    st.sidebar.markdown("### Filter data")
    def pilih(label, kolom):
        opsi = sorted(data[kolom].unique())
        return st.sidebar.multiselect(label, opsi, default=opsi)
    tahun = pilih("Tahun", "Tahun")
    region, kat = pilih("Wilayah", "Region"), pilih("Kategori", "Category")
    seg, kirim = pilih("Segmen pelanggan", "Segment"), pilih("Mode pengiriman", "Ship_Mode")
    dasar = data[data.Region.isin(region) & data.Category.isin(kat)
                 & data.Segment.isin(seg) & data.Ship_Mode.isin(kirim)]
    return dasar[dasar.Tahun.isin(tahun)], dasar, (max(tahun) if tahun else data.Tahun.max())


def usd(x):
    if x >= 1e6: return f"${x/1e6:,.2f} jt"
    if x >= 1e3: return f"${x/1e3:,.1f} rb"
    return f"${x:,.0f}"


def delta(skrg, lalu, label):
    if not lalu: return "Belum ada pembanding"
    p = (skrg - lalu) / lalu * 100
    kls, panah = ("naik", "▲") if p >= 0 else ("turun", "▼")
    return f'<span class="{kls}">{panah} {abs(p):.1f}%</span> vs {label}'


IKON = {"Penjualan": "$", "Belanja": "$", "Pesanan": "#", "Pelanggan": "☺",
        "Kirim": "➜", "Mode": "➜", "Terlama": "⏱"}


def css():
    st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
.stApp {{ background:#EEF1F4; color:{TEKS}; color-scheme:light; }}
.stApp h1,.stApp h2,.stApp h3,.stApp p,.stApp label,.stApp li,.hero,.kpi,.insight,.brand
  {{ font-family:'Plus Jakarta Sans',sans-serif; color:{TEKS}; }}
.block-container {{ padding-top:2rem; max-width:1400px; }}
header[data-testid="stHeader"] {{ background:transparent; }}
footer {{ visibility:hidden; }}

/* Sidebar */
section[data-testid="stSidebar"] {{ background:#fff; border-right:1px solid #E3E7EB; }}
section[data-testid="stSidebar"] label,section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] h3 {{ color:{TEKS} !important; }}
div[data-baseweb="select"]>div,div[data-baseweb="input"]>div {{ background:#F4F6F8 !important;
  border:1px solid #E3E7EB !important; border-radius:10px !important; }}
div[data-baseweb="select"] *,div[data-baseweb="input"] input {{ color:{TEKS}; }}
span[data-baseweb="tag"] {{ background:{AKSEN} !important; border-radius:8px !important; }}
span[data-baseweb="tag"],span[data-baseweb="tag"] * {{ color:#fff !important; }}
.brand {{ display:flex; align-items:center; gap:12px; margin:4px 0 18px; }}
.brand .logo {{ width:40px; height:40px; border-radius:12px; display:grid; place-items:center;
  background:linear-gradient(135deg,#0F766E,#2A9D8F); color:#fff; font-weight:800; font-size:1.2rem; }}
.brand b {{ display:block; font-size:1rem; }} .brand span {{ font-size:.75rem; color:{PUDAR}; }}

/* Banner */
.hero {{ position:relative; overflow:hidden; color:#fff; border-radius:22px; padding:30px 36px; margin-bottom:1.5rem;
  background:radial-gradient(circle at 88% 15%,rgba(255,255,255,.20) 0,transparent 34%),
  radial-gradient(circle at 62% 130%,rgba(255,255,255,.14) 0,transparent 46%),
  linear-gradient(120deg,#082B29 0%,#0F766E 62%,#2A9D8F 100%);
  box-shadow:0 12px 30px rgba(15,118,110,.25); }}
.hero .t {{ font-size:2.1rem; font-weight:800; letter-spacing:-.025em; color:#fff; }}
.hero .s {{ opacity:.88; margin-top:6px; font-size:.97rem; max-width:62ch; color:#fff; }}
.hero .chip {{ display:inline-block; margin:16px 8px 0 0; padding:5px 13px; border-radius:999px;
  background:rgba(255,255,255,.15); border:1px solid rgba(255,255,255,.25); font-size:.78rem; color:#fff; }}

/* Kartu KPI */
.kpi {{ position:relative; background:#fff; border-radius:18px; padding:20px 22px; height:100%;
  border:1px solid #E6EAEE; box-shadow:0 1px 2px rgba(16,24,40,.04),0 8px 22px rgba(16,24,40,.06);
  transition:transform .18s ease,box-shadow .18s ease; }}
.kpi:hover {{ transform:translateY(-3px); box-shadow:0 14px 30px rgba(16,24,40,.12); }}
.kpi .ik {{ position:absolute; top:16px; right:18px; width:34px; height:34px; border-radius:10px;
  display:grid; place-items:center; background:#E6F3F1; color:{AKSEN}; font-weight:800; }}
.kpi .l {{ color:{PUDAR}; font-size:.82rem; font-weight:600; padding-right:40px; }}
.kpi .v {{ color:{TEKS}; font-size:1.9rem; font-weight:800; letter-spacing:-.02em; line-height:1.15; margin-top:6px; }}
.kpi .d {{ color:{PUDAR}; font-size:.78rem; margin-top:10px; }}
.kpi .naik {{ color:{AKSEN}; font-weight:700; }} .kpi .turun {{ color:#B42318; font-weight:700; }}
.kpi.utama {{ background:linear-gradient(135deg,#0F766E,#08413D); border:none; }}
.kpi.utama .l,.kpi.utama .d {{ color:#CFE9E6; }} .kpi.utama .v {{ color:#fff; }}
.kpi.utama .naik {{ color:#fff; }} .kpi.utama .turun {{ color:#FFD2CC; }}
.kpi.utama .ik {{ background:rgba(255,255,255,.18); color:#fff; }}

/* Insight & grafik */
.insight {{ background:#fff; border-radius:18px; padding:20px 26px; border:1px solid #E6EAEE;
  border-left:6px solid {AKSEN}; box-shadow:0 1px 2px rgba(16,24,40,.04),0 8px 22px rgba(16,24,40,.06); }}
.insight>b {{ font-size:1.05rem; }} .insight li b {{ color:{AKSEN}; }} .insight li {{ margin-bottom:7px; }}
div[data-testid="stPlotlyChart"],div[data-testid="stDataFrame"] {{ background:#fff; border-radius:18px;
  padding:10px; border:1px solid #E6EAEE; box-shadow:0 1px 2px rgba(16,24,40,.04),0 8px 22px rgba(16,24,40,.06); }}
</style>""", unsafe_allow_html=True)


def judul(t, s):
    df, chips = st.session_state.get("df"), ""
    if df is not None:
        th = f"{df.Tahun.min()}–{df.Tahun.max()}" if df.Tahun.min() != df.Tahun.max() else str(df.Tahun.min())
        chips = "".join(f'<span class="chip">{c}</span>' for c in
                        (f"{len(df):,} item transaksi", f"Tahun {th}", f"{df.Region.nunique()} wilayah"))
    st.markdown(f'<div class="hero"><div class="t">{t}</div><div class="s">{s}</div>{chips}</div>',
                unsafe_allow_html=True)


def kartu(kol, label, nilai, sub="", utama=False):
    ik = next((v for k, v in IKON.items() if k in label), "◆")
    kol.markdown(f'<div class="kpi{" utama" if utama else ""}"><div class="ik">{ik}</div>'
                 f'<div class="l">{label}</div><div class="v">{nilai}</div><div class="d">{sub}</div></div>',
                 unsafe_allow_html=True)


def insight(butir):
    st.markdown('<div class="insight"><b>Temuan utama</b><ul>'
                + "".join(f"<li>{b}</li>" for b in butir) + "</ul></div>", unsafe_allow_html=True)


def tata(fig, tinggi=360):
    fam = "Plus Jakarta Sans, sans-serif"
    fig.update_layout(
        height=tinggi, margin=dict(l=14, r=14, t=58, b=14), template="simple_white",
        paper_bgcolor="#fff", plot_bgcolor="#fff", font=dict(family=fam, color=TEKS, size=12),
        title=dict(font=dict(size=16, color=TEKS), x=0.02, xanchor="left"),
        legend=dict(orientation="h", y=-0.18, x=0, title=None),
        hoverlabel=dict(bgcolor="#082B29", font=dict(family=fam, color="#fff")),
        colorway=[AKSEN, MUDA, NETRAL, "#2A9D8F"],
        modebar_remove=["zoom", "pan", "select", "lasso", "zoomIn", "zoomOut", "autoscale", "resetScale"])
    fig.update_yaxes(gridcolor="#E9EDF0", zeroline=False, title_font=dict(size=11, color=PUDAR))
    fig.update_xaxes(title_font=dict(size=11, color=PUDAR))
    return fig
