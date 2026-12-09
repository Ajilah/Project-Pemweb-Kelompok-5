import plotly.express as px
import streamlit as st
from core import *

df = st.session_state["df"]
judul("Analisis Pelanggan", "Siapa pelanggan terbaik dan bagaimana pola belanja mereka")

po = df.groupby("Customer_ID").Order_ID.nunique()
per = df.groupby("Customer_ID").Sales.sum()
c = st.columns(3)
kartu(c[0], "Total Pelanggan", f"{len(per):,}", "Pelanggan unik", True)
kartu(c[1], "Pelanggan Berulang", f"{(po > 1).mean():.0%}", "Memesan lebih dari sekali")
kartu(c[2], "Rata-rata Belanja / Pelanggan", usd(per.mean()), "Total penjualan ÷ pelanggan")
st.write("")

a, b = st.columns(2)
top = df.groupby("Customer_Name").Sales.sum().nlargest(10).reset_index().sort_values("Sales")
f = px.bar(top, x="Sales", y="Customer_Name", orientation="h", title="10 pelanggan teratas", labels={"Sales": "USD", "Customer_Name": ""})
f.update_traces(marker_color=AKSEN)
a.plotly_chart(tata(f, 400), width="stretch")

sg = df.groupby("Segment").Sales.sum().reset_index()
f = px.pie(sg, names="Segment", values="Sales", hole=.6, title="Porsi segmen pelanggan", color_discrete_sequence=SKALA)
b.plotly_chart(tata(f, 400), width="stretch")

nilai = df.groupby("Order_ID").Sales.sum().reset_index()
f = px.histogram(nilai[nilai.Sales < nilai.Sales.quantile(.98)], x="Sales", nbins=40,
                 title="Sebaran nilai pesanan (98% terbawah)", labels={"Sales": "Nilai pesanan (USD)"})
f.update_traces(marker_color=MUDA)
st.plotly_chart(tata(f, 320), width="stretch")