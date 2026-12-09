import plotly.express as px
import streamlit as st
from core import *

df, dasar, th = (st.session_state[k] for k in ("df", "dasar", "tahun"))
judul("Ringkasan Penjualan", "Gambaran cepat performa penjualan 2015–2018 sesuai filter yang dipilih")

tot, n = df.Sales.sum(), df.Order_ID.nunique()
sk, sp = (dasar.loc[dasar.Tahun == t, "Sales"].sum() for t in (th, th - 1))
c = st.columns(4)
kartu(c[0], "Total Penjualan", usd(tot), delta(sk, sp, th - 1), True)
kartu(c[1], "Jumlah Pesanan", f"{n:,}", f"{len(df):,} item terjual")
kartu(c[2], "Pelanggan Aktif", f"{df.Customer_ID.nunique():,}", "Pelanggan unik")
kartu(c[3], "Rata-rata Nilai Pesanan", f"${tot / n:,.0f}", "Penjualan ÷ pesanan")
st.write("")

bln = df.groupby("Bulan").Sales.sum()
kat = df.groupby("Category").Sales.sum().sort_values(ascending=False)
reg = df.groupby("Region").Sales.sum().sort_values(ascending=False)
sub = df.groupby("Sub_Category").Sales.sum().sort_values(ascending=False)
insight([
    f"Bulan terbaik <b>{BULAN[bln.idxmax().month - 1]} {bln.idxmax().year}</b> dengan {usd(bln.max())}.",
    f"Kategori <b>{kat.index[0]}</b> menyumbang <b>{kat.iloc[0] / tot:.0%}</b> penjualan; sub-kategori terbesar <b>{sub.index[0]}</b>.",
    f"Wilayah <b>{reg.index[0]}</b> memimpin dengan <b>{reg.iloc[0] / tot:.0%}</b> dari total.",
])
st.write("")

a, b = st.columns([2, 1])
f = px.area(bln.reset_index(), x="Bulan", y="Sales", title="Tren penjualan bulanan",
            labels={"Bulan": "", "Sales": "USD"})
f.update_traces(line_color=AKSEN, fillcolor="rgba(15,118,110,.15)")
a.plotly_chart(tata(f), width="stretch")
f = px.pie(kat.reset_index(), names="Category", values="Sales", hole=.6,
           title="Porsi per kategori", color_discrete_sequence=SKALA)
b.plotly_chart(tata(f), width="stretch")

yo = df.groupby(["Tahun", "Bulan_No"], as_index=False).Sales.sum()
yo["Tahun"], yo["Bln"] = yo.Tahun.astype(str), yo.Bulan_No.map(lambda m: BULAN[m - 1])
f = px.line(yo, x="Bln", y="Sales", color="Tahun", markers=True, category_orders={"Bln": BULAN},
            color_discrete_map=WARNA_TAHUN, title="Perbandingan antartahun per bulan",
            labels={"Bln": "", "Sales": "USD"})
st.plotly_chart(tata(f, 340), width="stretch")