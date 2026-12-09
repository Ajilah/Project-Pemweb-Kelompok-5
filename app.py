import streamlit as st

st.set_page_config(page_title="Superstore Analytics", page_icon="📊", layout="wide")

from core import css, filter_sidebar, muat_data  # noqa: E402

css()
try:
    with st.spinner("Memuat data penjualan..."):
        data = muat_data()
except FileNotFoundError:
    st.error("File `superstore.csv` tidak ditemukan. Letakkan sejajar dengan `app.py`.")
    st.stop()
except Exception as e:  # noqa: BLE001
    st.error(f"Gagal memuat data: {e}")
    st.stop()

df, dasar, tahun = filter_sidebar(data)
if df.empty:
    st.warning("Tidak ada data yang cocok dengan filter. Silakan longgarkan filter di sisi kiri.")
    st.stop()
st.session_state.update(df=df, dasar=dasar, tahun=tahun)

hal = lambda f, t, i, **k: st.Page(f"halaman/{f}.py", title=t, icon=f":material/{i}:", **k)
st.navigation([
    hal("ringkasan", "Ringkasan", "dashboard", default=True),
    hal("produk", "Produk", "inventory_2"),
    hal("wilayah", "Wilayah", "map"),
    hal("pelanggan", "Pelanggan", "groups"),
    hal("pengiriman", "Pengiriman", "local_shipping"),
    hal("data_detail", "Data Detail", "table_view"),
]).run()