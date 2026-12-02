"""
Dashboard Penjualan Superstore - Final Project (Streamlit)
Pilar: Ekstraksi -> Pembersihan -> Visualisasi -> Deployment
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# ----------------------------------------------------------------------------
# 1. KONFIGURASI HALAMAN & PALET WARNA (aturan 60-30-10)
#    60% latar gradasi hijau
#    30% kartu putih
#    10% aksen teal
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="Dashboard Penjualan Superstore",
    page_icon="📊",
    layout="wide",
)

AKSEN = "#0F766E"
AKSEN_MUDA = "#99C9C4"
NETRAL = "#B8C0C8"
TEKS = "#16202A"
TEKS_PUDAR = "#5B6773"

st.markdown(
    f"""
    <style>
    .block-container {{ padding-top: 2rem; padding-bottom: 3rem; max-width: 1400px; }}

    /* ---------- Latar utama: gradasi hijau tua -> hijau terang ---------- */
    .stApp {{
        background: linear-gradient(160deg, #0B4F4A 0%, #137A6C 40%, #3FA593 75%, #5CB3A1 100%);
        background-attachment: fixed;
    }}
    header[data-testid="stHeader"] {{ background: transparent; }}

    /* ---------- Judul & caption di luar kartu (putih) ---------- */
    .stApp h1, [data-testid="stHeading"] h1 {{
        color: #FFFFFF !important;
        letter-spacing: -0.01em;
        text-shadow: 0 2px 10px rgba(5, 40, 37, 0.35);
    }}
    .stApp [data-testid="stCaptionContainer"],
    .stApp [data-testid="stCaptionContainer"] p {{
        color: #EAF7F3 !important;
    }}

    /* ---------- Kartu KPI ---------- */
    .kpi {{
        background: #FFFFFF; border: 1px solid #DCE1E6; border-radius: 14px;
        padding: 18px 20px; height: 100%;
    }}
    .kpi .label {{ color: {TEKS_PUDAR}; font-size: 0.85rem; margin-bottom: 6px; }}
    .kpi .value {{ color: {TEKS}; font-size: 1.9rem; font-weight: 700; line-height: 1.1; }}
    .kpi .delta {{ font-size: 0.8rem; margin-top: 8px; color: {TEKS_PUDAR}; }}
    .kpi .naik  {{ color: {AKSEN}; font-weight: 600; }}
    .kpi .turun {{ color: #B42318; font-weight: 600; }}
    .kpi.utama {{ border-left: 6px solid {AKSEN}; }}

    /* ---------- Kotak insight ---------- */
    .insight {{
        background: #FFFFFF; border: 1px solid #DCE1E6; border-left: 6px solid {AKSEN};
        border-radius: 14px; padding: 18px 22px; margin-bottom: 1.2rem;
    }}
    .insight h4 {{ margin: 0 0 8px 0; color: {TEKS}; }}
    .insight ul {{ margin: 0; padding-left: 1.1rem; color: {TEKS}; }}
    .insight li {{ margin-bottom: 4px; }}

    /* ---------- Grafik & expander ---------- */
    div[data-testid="stPlotlyChart"] {{
        background: #FFFFFF; border: 1px solid #DCE1E6; border-radius: 14px; padding: 8px;
    }}
    div[data-testid="stExpander"] {{
        background: #FFFFFF; border-radius: 14px; border: 1px solid #DCE1E6;
    }}
    div[data-testid="stExpander"] summary p {{ color: {TEKS} !important; }}

    /* ---------- Bayangan kartu ---------- */
    .kpi, .insight, div[data-testid="stPlotlyChart"], div[data-testid="stExpander"] {{
        box-shadow: 0 8px 24px rgba(5, 40, 37, 0.25);
    }}

    /* ---------- Sidebar ---------- */
    section[data-testid="stSidebar"],
    section[data-testid="stSidebar"] > div,
    [data-testid="stSidebarContent"] {{
        background: linear-gradient(180deg, #0B4F4A 0%, #137A6C 60%, #1B8A7A 100%) !important;
    }}
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] label p,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {{
        color: #FFFFFF !important;
    }}
    section[data-testid="stSidebar"] div[data-baseweb="select"] > div {{
        background: #F4FAF8 !important;
        border-radius: 10px;
    }}
    section[data-testid="stSidebar"] span[data-baseweb="tag"] {{
        background: #0F766E !important;
        color: #FFFFFF !important;
    }}

    .side-brand {{
        padding: 6px 0 14px 0; margin-bottom: 10px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.25);
    }}
    .side-brand .judul {{ color: #FFFFFF; font-size: 1.15rem; font-weight: 700; }}
    .side-brand .sub {{ color: #CFEAE4; font-size: 0.8rem; margin-top: 2px; }}
    .side-card {{
        background: rgba(255, 255, 255, 0.14); border: 1px solid rgba(255, 255, 255, 0.25);
        border-radius: 12px; padding: 12px 14px; margin-top: 14px; color: #FFFFFF;
    }}
    .side-card .kecil {{ font-size: 0.78rem; color: #CFEAE4; }}
    .side-card .besar {{ font-size: 1.4rem; font-weight: 700; }}
    </style>
    """,
    unsafe_allow_html=True,
)

# Kode negara bagian AS untuk peta choropleth
KODE_NEGARA_BAGIAN = {
    "Alabama": "AL", "Arizona": "AZ", "Arkansas": "AR", "California": "CA",
    "Colorado": "CO", "Connecticut": "CT", "Delaware": "DE",
    "District of Columbia": "DC", "Florida": "FL", "Georgia": "GA", "Idaho": "ID",
    "Illinois": "IL", "Indiana": "IN", "Iowa": "IA", "Kansas": "KS",
    "Kentucky": "KY", "Louisiana": "LA", "Maine": "ME", "Maryland": "MD",
    "Massachusetts": "MA", "Michigan": "MI", "Minnesota": "MN",
    "Mississippi": "MS", "Missouri": "MO", "Montana": "MT", "Nebraska": "NE",
    "Nevada": "NV", "New Hampshire": "NH", "New Jersey": "NJ",
    "New Mexico": "NM", "New York": "NY", "North Carolina": "NC",
    "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK", "Oregon": "OR",
    "Pennsylvania": "PA", "Rhode Island": "RI", "South Carolina": "SC",
    "South Dakota": "SD", "Tennessee": "TN", "Texas": "TX", "Utah": "UT",
    "Vermont": "VT", "Virginia": "VA", "Washington": "WA",
    "West Virginia": "WV", "Wisconsin": "WI", "Wyoming": "WY",
}

BULAN_ID = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
            "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


# ----------------------------------------------------------------------------
# 2. PEMUATAN & PEMBERSIHAN DATA (di-cache agar filter terasa instan)
# ----------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def muat_data(path: str) -> pd.DataFrame:
    # File CSV ini memakai encoding latin-1 (bukan UTF-8)
    df = pd.read_csv(path, encoding="latin-1")
    df.columns = df.columns.str.strip().str.replace(" ", "_").str.replace("-", "_")

    # Tanggal berformat dd/mm/yyyy -> wajib dayfirst=True
    df["Order_Date"] = pd.to_datetime(df["Order_Date"], dayfirst=True, errors="coerce")
    df["Ship_Date"] = pd.to_datetime(df["Ship_Date"], dayfirst=True, errors="coerce")
    df = df.dropna(subset=["Order_Date", "Ship_Date"])

    # Missing value Postal_Code: seluruhnya kota Burlington, Vermont (kode pos 05401)
    df.loc[df["Postal_Code"].isna() & (df["City"] == "Burlington"), "Postal_Code"] = 5401
    df["Postal_Code"] = df["Postal_Code"].astype("Int64").astype(str).str.zfill(5)

    # Hapus duplikat (jika ada) & buat kolom turunan
    df = df.drop_duplicates()
    df["Tahun"] = df["Order_Date"].dt.year
    df["Bulan"] = df["Order_Date"].dt.to_period("M").dt.to_timestamp()
    df["Lama_Kirim"] = (df["Ship_Date"] - df["Order_Date"]).dt.days
    df["Kode_State"] = df["State"].map(KODE_NEGARA_BAGIAN)
    return df


def usd_ringkas(x: float) -> str:
    """Format angka besar: 1250000 -> $1.25 jt (mata uang dataset: USD)."""
    if x >= 1_000_000:
        return f"${x / 1_000_000:,.2f} jt"
    if x >= 1_000:
        return f"${x / 1_000:,.1f} rb"
    return f"${x:,.0f}"


def kartu_kpi(kolom, label, nilai, delta_html="", utama=False):
    kelas = "kpi utama" if utama else "kpi"
    kolom.markdown(
        f'<div class="{kelas}"><div class="label">{label}</div>'
        f'<div class="value">{nilai}</div><div class="delta">{delta_html}</div></div>',
        unsafe_allow_html=True,
    )


def delta_persen(sekarang, sebelumnya, label_pembanding):
    if not sebelumnya:
        return "Tidak ada pembanding"
    persen = (sekarang - sebelumnya) / sebelumnya * 100
    kelas, panah = ("naik", "▲") if persen >= 0 else ("turun", "▼")
    return f'<span class="{kelas}">{panah} {abs(persen):.1f}%</span> vs {label_pembanding}'


def gaya_grafik(fig, tinggi=380):
    fig.update_layout(
        height=tinggi,
        margin=dict(l=10, r=10, t=50, b=10),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(color=TEKS),
        title=dict(font=dict(size=16)),
        legend=dict(orientation="h", yanchor="bottom", y=-0.25, x=0),
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#E6EAEE")
    return fig


# ----------------------------------------------------------------------------
# 3. LOAD DATA DENGAN FEEDBACK UNTUK PENGGUNA
# ----------------------------------------------------------------------------
PATH_CSV = Path(__file__).parent / "superstore.csv"  # sejajar dengan file .py ini

try:
    with st.spinner("Memuat data penjualan..."):
        data = muat_data(str(PATH_CSV))
except FileNotFoundError:
    st.error("File `superstore.csv` tidak ditemukan. Letakkan di folder yang sama dengan file aplikasi.")
    st.stop()
except Exception as e:  # noqa: BLE001
    st.error(f"Gagal memuat data: {e}")
    st.stop()

# ----------------------------------------------------------------------------
# 4. FILTER INTERAKTIF (SIDEBAR)
# ----------------------------------------------------------------------------
st.sidebar.markdown(
    '<div class="side-brand"><div class="judul"> Filter Data</div>'
    '<div class="sub">Superstore · 2015–2018</div></div>',
    unsafe_allow_html=True,
)

semua_tahun = sorted(data["Tahun"].unique())
pilih_tahun = st.sidebar.multiselect("Tahun", semua_tahun, default=semua_tahun)
pilih_region = st.sidebar.multiselect(
    "Wilayah (Region)", sorted(data["Region"].unique()), default=sorted(data["Region"].unique())
)
pilih_kategori = st.sidebar.multiselect(
    "Kategori Produk", sorted(data["Category"].unique()), default=sorted(data["Category"].unique())
)
pilih_segmen = st.sidebar.multiselect(
    "Segmen Pelanggan", sorted(data["Segment"].unique()), default=sorted(data["Segment"].unique())
)
pilih_kirim = st.sidebar.multiselect(
    "Mode Pengiriman", sorted(data["Ship_Mode"].unique()), default=sorted(data["Ship_Mode"].unique())
)
st.sidebar.caption("Kosongkan semua pilihan pada satu filter untuk melihat pesan peringatan.")

# Filter selain tahun (dipakai juga untuk pembanding tahun sebelumnya)
dasar = data[
    data["Region"].isin(pilih_region)
    & data["Category"].isin(pilih_kategori)
    & data["Segment"].isin(pilih_segmen)
    & data["Ship_Mode"].isin(pilih_kirim)
]
df = dasar[dasar["Tahun"].isin(pilih_tahun)]

# Kartu info di sidebar (berubah otomatis mengikuti filter)
st.sidebar.markdown(
    f'<div class="side-card"><div class="kecil">Data terfilter</div>'
    f'<div class="besar">{len(df):,} baris</div>'
    f'<div class="kecil">dari {len(data):,} total baris</div></div>',
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# 5. HEADER
# ----------------------------------------------------------------------------
st.title("Dashboard Penjualan Superstore")
st.caption(
    "Periode data 2015–2018 · Amerika Serikat · Nilai penjualan dalam USD. "
    "Gunakan filter di sisi kiri untuk menelusuri segmen yang ingin dilihat."
)

if df.empty:
    st.warning("Tidak ada data yang cocok dengan filter yang dipilih. Silakan longgarkan filter.")
    st.stop()

# ----------------------------------------------------------------------------
# 6. HITUNG KPI
# ----------------------------------------------------------------------------
total_sales = df["Sales"].sum()
total_order = df["Order_ID"].nunique()
total_pelanggan = df["Customer_ID"].nunique()
rata_order = total_sales / total_order
rata_kirim = df["Lama_Kirim"].mean()

tahun_terbaru = max(pilih_tahun)
sales_terbaru = dasar.loc[dasar["Tahun"] == tahun_terbaru, "Sales"].sum()
sales_sebelumnya = dasar.loc[dasar["Tahun"] == tahun_terbaru - 1, "Sales"].sum()
delta_sales = (
    delta_persen(sales_terbaru, sales_sebelumnya, tahun_terbaru - 1)
    if sales_sebelumnya
    else "Tahun pertama data"
)

# ----------------------------------------------------------------------------
# 7. INSIGHT OTOMATIS (mulai dari insight, bukan dari kode)
# ----------------------------------------------------------------------------
per_bulan = df.groupby("Bulan")["Sales"].sum()
bulan_puncak = per_bulan.idxmax()
kat_top = df.groupby("Category")["Sales"].sum().sort_values(ascending=False)
region_top = df.groupby("Region")["Sales"].sum().sort_values(ascending=False)
state_top = df.groupby("State")["Sales"].sum().sort_values(ascending=False)
sub_top = df.groupby("Sub_Category")["Sales"].sum().sort_values(ascending=False)

st.markdown(
    f"""
    <div class="insight">
      <h4>Temuan utama</h4>
      <ul>
        <li>Total penjualan <b>{usd_ringkas(total_sales)}</b> dari <b>{total_order:,}</b> pesanan.
            Bulan tertinggi: <b>{BULAN_ID[bulan_puncak.month - 1]} {bulan_puncak.year}</b>
            ({usd_ringkas(per_bulan.max())}).</li>
        <li>Kategori <b>{kat_top.index[0]}</b> menyumbang
            <b>{kat_top.iloc[0] / total_sales:.0%}</b> dari penjualan; sub-kategori terbesar adalah
            <b>{sub_top.index[0]}</b>.</li>
        <li>Wilayah <b>{region_top.index[0]}</b> memimpin ({region_top.iloc[0] / total_sales:.0%}),
            dengan negara bagian terkuat <b>{state_top.index[0]}</b>
            ({state_top.iloc[0] / total_sales:.0%} dari total).</li>
      </ul>
    </div>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# 8. KARTU KPI
# ----------------------------------------------------------------------------
k1, k2, k3, k4, k5 = st.columns(5)
kartu_kpi(k1, "Total Penjualan", usd_ringkas(total_sales), delta_sales, utama=True)
kartu_kpi(k2, "Jumlah Pesanan", f"{total_order:,}", f"{len(df):,} baris item")
kartu_kpi(k3, "Jumlah Pelanggan", f"{total_pelanggan:,}", "Pelanggan unik")
kartu_kpi(k4, "Rata-rata Nilai Pesanan", f"${rata_order:,.0f}", "Penjualan ÷ pesanan")
kartu_kpi(k5, "Rata-rata Lama Kirim", f"{rata_kirim:.1f} hari", "Tanggal kirim − tanggal pesan")

st.write("")

# ----------------------------------------------------------------------------
# 9. VISUALISASI
# ----------------------------------------------------------------------------
# Baris 1: tren + komposisi kategori
g1, g2 = st.columns([2, 1])

tren = df.groupby("Bulan", as_index=False)["Sales"].sum()
fig_tren = px.line(
    tren, x="Bulan", y="Sales", markers=True,
    title="Tren Penjualan Bulanan",
    labels={"Bulan": "", "Sales": "Penjualan (USD)"},
)
fig_tren.update_traces(line_color=AKSEN, marker=dict(size=6, color=AKSEN))
fig_tren.update_yaxes(tickprefix="$", tickformat=",.0f")
g1.plotly_chart(gaya_grafik(fig_tren), width="stretch")

fig_kat = px.pie(
    kat_top.reset_index(), names="Category", values="Sales", hole=0.55,
    title="Komposisi Penjualan per Kategori",
    color_discrete_sequence=[AKSEN, AKSEN_MUDA, NETRAL],
)
fig_kat.update_traces(textinfo="percent", sort=False)
g2.plotly_chart(gaya_grafik(fig_kat), width="stretch")

# Baris 2: peta + sub-kategori
g3, g4 = st.columns([3, 2])

peta = df.groupby(["State", "Kode_State"], as_index=False)["Sales"].sum()
fig_peta = px.choropleth(
    peta, locations="Kode_State", locationmode="USA-states", scope="usa",
    color="Sales", hover_name="State",
    color_continuous_scale=["#E3F1EF", AKSEN, "#0A3F3B"],
    title="Penjualan per Negara Bagian",
    labels={"Sales": "Penjualan (USD)"},
)
fig_peta.update_layout(coloraxis_colorbar=dict(title="USD", thickness=12))
g3.plotly_chart(gaya_grafik(fig_peta, 420), width="stretch")

sub = sub_top.reset_index().sort_values("Sales")
sub["Warna"] = [AKSEN if i >= len(sub) - 3 else NETRAL for i in range(len(sub))]
fig_sub = px.bar(
    sub, x="Sales", y="Sub_Category", orientation="h",
    title="Penjualan per Sub-Kategori (3 teratas disorot)",
    labels={"Sales": "Penjualan (USD)", "Sub_Category": ""},
)
fig_sub.update_traces(marker_color=sub["Warna"])
fig_sub.update_xaxes(tickprefix="$", tickformat=",.0f")
g4.plotly_chart(gaya_grafik(fig_sub, 420), width="stretch")

# Baris 3: produk teratas + segmen/region
g5, g6 = st.columns([3, 2])

top_produk = (
    df.groupby("Product_Name")["Sales"].sum().nlargest(10).reset_index().sort_values("Sales")
)
top_produk["Nama"] = top_produk["Product_Name"].str.slice(0, 45)
fig_prod = px.bar(
    top_produk, x="Sales", y="Nama", orientation="h",
    title="10 Produk dengan Penjualan Tertinggi",
    labels={"Sales": "Penjualan (USD)", "Nama": ""},
    hover_data={"Product_Name": True, "Nama": False},
)
fig_prod.update_traces(marker_color=AKSEN)
fig_prod.update_xaxes(tickprefix="$", tickformat=",.0f")
g5.plotly_chart(gaya_grafik(fig_prod, 400), width="stretch")

seg_reg = df.groupby(["Region", "Segment"], as_index=False)["Sales"].sum()
fig_seg = px.bar(
    seg_reg, x="Region", y="Sales", color="Segment", barmode="group",
    title="Penjualan per Wilayah & Segmen",
    labels={"Sales": "Penjualan (USD)", "Region": ""},
    color_discrete_sequence=[AKSEN, AKSEN_MUDA, NETRAL],
)
fig_seg.update_yaxes(tickprefix="$", tickformat=",.0f")
g6.plotly_chart(gaya_grafik(fig_seg, 400), width="stretch")

# ----------------------------------------------------------------------------
# 10. TABEL DETAIL (dibungkus expander agar tata letak tetap rapi)
# ----------------------------------------------------------------------------
st.write("")
with st.expander(f"Lihat data detail ({len(df):,} baris)"):
    kolom_tampil = [
        "Order_ID", "Order_Date", "Ship_Date", "Ship_Mode", "Customer_Name", "Segment",
        "Region", "State", "City", "Category", "Sub_Category", "Product_Name", "Sales",
    ]
    tabel = df[kolom_tampil].sort_values("Order_Date", ascending=False)
    st.dataframe(tabel, width="stretch", hide_index=True)
    st.download_button(
        "Unduh data terfilter (CSV)",
        tabel.to_csv(index=False).encode("utf-8"),
        file_name="superstore_terfilter.csv",
        mime="text/csv",
    )

st.caption("Sumber data: Superstore sales dataset · Dibangun dengan Python, Pandas, Plotly, dan Streamlit.")