import streamlit as st
from core import *

df = st.session_state["df"]
judul("Data Detail", "Telusuri transaksi satu per satu dan unduh hasil filter")

q = st.text_input("Cari pelanggan, produk, atau kota", placeholder="mis. Chair, Seattle, Claire")
if q:
    mask = df[["Customer_Name", "Product_Name", "City"]].apply(lambda s: s.str.contains(q, case=False, na=False)).any(axis=1)
    df = df[mask]
kol = ["Order_ID", "Order_Date", "Ship_Mode", "Customer_Name", "Segment", "Region", "State", "City",
       "Category", "Sub_Category", "Product_Name", "Sales"]
tabel = df[kol].sort_values("Order_Date", ascending=False)
st.caption(f"{len(tabel):,} baris")
st.dataframe(tabel, width="stretch", hide_index=True, height=520)
st.download_button("Unduh CSV", tabel.to_csv(index=False).encode("utf-8"), "superstore_terfilter.csv", "text/csv")