import plotly.express as px
import streamlit as st
from core import *

df = st.session_state["df"]
judul("Analisis Produk", "Kategori, sub-kategori, dan produk dengan kontribusi penjualan terbesar")

t = df.groupby(["Category", "Sub_Category"], as_index=False).Sales.sum()
f = px.treemap(t, path=["Category", "Sub_Category"], values="Sales", color="Category",
               color_discrete_sequence=SKALA, title="Peta kontribusi penjualan")
f.update_traces(textinfo="label+percent root")
st.plotly_chart(tata(f, 420), width="stretch")

a, b = st.columns(2)
s = t.sort_values("Sales")
f = px.bar(s, x="Sales", y="Sub_Category", color="Category", orientation="h",
           color_discrete_sequence=SKALA, title="Penjualan per sub-kategori", labels={"Sales": "USD", "Sub_Category": ""})
a.plotly_chart(tata(f, 440), width="stretch")

p = df.groupby("Product_Name").Sales.sum().nlargest(10).reset_index().sort_values("Sales")
p["Nama"] = p.Product_Name.str.slice(0, 38)
f = px.bar(p, x="Sales", y="Nama", orientation="h", title="10 produk terlaris",
           labels={"Sales": "USD", "Nama": ""}, hover_data={"Product_Name": True, "Nama": False})
f.update_traces(marker_color=AKSEN)
b.plotly_chart(tata(f, 440), width="stretch")