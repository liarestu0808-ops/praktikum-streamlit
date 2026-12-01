import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Perbandingan Wilayah",
    page_icon="📊",
    layout="wide",
)

st.title("Perbandingan Omzet Antar Wilayah")
st.caption("Pilih dua wilayah untuk membandingkan total omzet, selisih, dan tren omzet bulanan.")


@st.cache_data
def load_data():
    df = pd.read_csv("data/penjualan.csv")
    df.columns = [col.strip().lower() for col in df.columns]

    date_candidates = ["tanggal", "tgl", "date", "order_date", "waktu", "bulan"]
    rev_candidates = ["omzet", "pendapatan", "revenue", "total", "penjualan", "sales", "amount"]
    reg_candidates = ["wilayah", "region", "area", "kota", "cabang", "provinsi"]

    date_col = next((c for c in date_candidates if c in df.columns), None)
    rev_col = next((c for c in rev_candidates if c in df.columns), None)
    reg_col = next((c for c in reg_candidates if c in df.columns), None)

    if not date_col or not reg_col:
        raise ValueError(
            f"Kolom wilayah atau tanggal tidak ditemukan. Kolom terbaca: {list(df.columns)}"
        )

    if rev_col:
        omzet_series = pd.to_numeric(df[rev_col], errors="coerce")
    elif "jumlah" in df.columns and "harga_satuan" in df.columns:
        jumlah = pd.to_numeric(df["jumlah"], errors="coerce")
        harga = pd.to_numeric(df["harga_satuan"], errors="coerce")
        omzet_series = jumlah * harga
    else:
        raise ValueError(
            f"Kolom omzet atau ('jumlah' & 'harga_satuan') tidak ditemukan. Kolom terbaca: {list(df.columns)}"
        )

    out = pd.DataFrame(
        {
            "wilayah": df[reg_col].astype(str).str.strip(),
            "tanggal": pd.to_datetime(df[date_col], errors="coerce"),
            "omzet": omzet_series,
        }
    ).dropna(subset=["wilayah", "tanggal", "omzet"])

    out = out[out["wilayah"] != ""]
    out["bulan"] = out["tanggal"].dt.to_period("M").dt.to_timestamp()
    return out


try:
    df = load_data()
except FileNotFoundError:
    st.error("Berkas 'penjualan.csv' tidak ditemukan di folder kerja saat ini.")
    st.stop()
except Exception as exc:
    st.error(f"Gagal memproses 'penjualan.csv': {exc}")
    st.stop()

wilayah_list = sorted(df["wilayah"].unique().tolist())

if len(wilayah_list) < 2:
    st.warning("Minimal dibutuhkan 2 wilayah berbeda di 'penjualan.csv' untuk melakukan perbandingan.")
    st.stop()

col_select_1, col_select_2 = st.columns(2)
with col_select_1:
    wilayah_1 = st.selectbox("Wilayah 1", options=wilayah_list, index=0)
with col_select_2:
    default_idx_2 = 1 if len(wilayah_list) > 1 else 0
    wilayah_2 = st.selectbox("Wilayah 2", options=wilayah_list, index=default_idx_2)

if wilayah_1 == wilayah_2:
    st.info("Anda memilih wilayah yang sama. Pilih dua wilayah berbeda untuk melihat perbandingan yang kontras.")

total_1 = df.loc[df["wilayah"] == wilayah_1, "omzet"].sum()
total_2 = df.loc[df["wilayah"] == wilayah_2, "omzet"].sum()
selisih = total_1 - total_2

kpi_1, kpi_2, kpi_3 = st.columns(3)
kpi_1.metric(label=f"Omzet {wilayah_1}", value=f"Rp {total_1:,.0f}")
kpi_2.metric(label=f"Omzet {wilayah_2}", value=f"Rp {total_2:,.0f}")
kpi_3.metric(
    label=f"Selisih ({wilayah_1} - {wilayah_2})",
    value=f"Rp {abs(selisih):,.0f}",
    delta=f"{selisih:+,.0f}",
)

df_pair = df[df["wilayah"].isin([wilayah_1, wilayah_2])].copy()
monthly = (
    df_pair.groupby(["bulan", "wilayah"], as_index=False)["omzet"]
    .sum()
    .sort_values("bulan")
)

pivot_monthly = (
    monthly.pivot(index="bulan", columns="wilayah", values="omzet")
    .reindex(columns=[wilayah_1, wilayah_2])
    .fillna(0)
)
pivot_monthly.index = pivot_monthly.index.strftime("%Y-%m")

st.subheader("Grafik Garis Omzet Bulanan")
st.line_chart(pivot_monthly, x_label="Bulan", y_label="Omzet (Rp)")