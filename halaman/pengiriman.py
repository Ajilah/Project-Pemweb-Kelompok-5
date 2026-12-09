import plotly.express as px
import streamlit as st
from core import *

df = st.session_state["df"]
judul("Analisis Pengiriman", "Kecepatan pengiriman dan pola waktu pemesanan")

c = st.columns(3)
kartu(c[0], "Rata-rata Lama Kirim", f"{df.Lama_Kirim.mean():.1f} hari", "Tanggal kirim − tanggal pesan", True)
kartu(c[1], "Pengiriman Terlama", f"{df.Lama_Kirim.max()} hari", "Maksimum pada data terfilter")
kartu(c[2], "Mode Terpopuler", df.Ship_Mode.value_counts().index[0], "Berdasarkan jumlah item")
st.write("")

a, b = st.columns(2)
m = df.Ship_Mode.value_counts().reset_index()
f = px.pie(m, names="Ship_Mode", values="count", hole=.6, title="Porsi mode pengiriman", color_discrete_sequence=SKALA + ["#E2E6EA"])
a.plotly_chart(tata(f, 360), width="stretch")

l = df.groupby("Ship_Mode").Lama_Kirim.mean().reset_index().sort_values("Lama_Kirim")
f = px.bar(l, x="Ship_Mode", y="Lama_Kirim", title="Rata-rata lama kirim per mode", labels={"Lama_Kirim": "Hari", "Ship_Mode": ""})
f.update_traces(marker_color=AKSEN)
b.plotly_chart(tata(f, 360), width="stretch")

pv = df.pivot_table(index="Hari", columns="Bulan_No", values="Sales", aggfunc="sum", fill_value=0)
pv = pv.reindex(index=range(7), columns=range(1, 13), fill_value=0)
pv.index, pv.columns = HARI, BULAN
f = px.imshow(pv, aspect="auto", color_continuous_scale=["#EEF6F5", AKSEN], title="Penjualan menurut hari dan bulan pemesanan")
st.plotly_chart(tata(f, 360), width="stretch")