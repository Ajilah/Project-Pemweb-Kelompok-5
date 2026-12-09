import plotly.express as px
import streamlit as st
from core import *

df = st.session_state["df"]
judul("Analisis Wilayah", "Sebaran penjualan di seluruh negara bagian dan kota Amerika Serikat")

peta = df.groupby(["State", "Kode_State"], as_index=False).Sales.sum()
f = px.choropleth(peta, locations="Kode_State", locationmode="USA-states", scope="usa", color="Sales",
                  hover_name="State", color_continuous_scale=["#E3F1EF", AKSEN, "#0A3431"],
                  title="Penjualan per negara bagian", labels={"Sales": "USD"})
st.plotly_chart(tata(f, 460), width="stretch")

a, b = st.columns(2)
s = peta.nlargest(10, "Sales").sort_values("Sales")
f = px.bar(s, x="Sales", y="State", orientation="h", title="10 negara bagian teratas", labels={"Sales": "USD", "State": ""})
f.update_traces(marker_color=AKSEN)
a.plotly_chart(tata(f, 400), width="stretch")

k = df.groupby("City").Sales.sum().nlargest(10).reset_index().sort_values("Sales")
f = px.bar(k, x="Sales", y="City", orientation="h", title="10 kota teratas", labels={"Sales": "USD", "City": ""})
f.update_traces(marker_color=MUDA)
b.plotly_chart(tata(f, 400), width="stretch")

r = df.groupby(["Tahun", "Region"], as_index=False).Sales.sum()
r["Tahun"] = r.Tahun.astype(str)
f = px.bar(r, x="Region", y="Sales", color="Tahun", barmode="group", color_discrete_map=WARNA_TAHUN,
           title="Penjualan wilayah per tahun", labels={"Sales": "USD", "Region": ""})
st.plotly_chart(tata(f, 340), width="stretch")