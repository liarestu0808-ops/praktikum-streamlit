# analisis_nilai.py - Tugas Pengembangan Mandiri Modul 9
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Analisis Nilai Mahasiswa", layout="wide")


# 1. Memuat data CSV dan menghitung nilai_akhir
@st.cache_data
def muat_data(path):
    df = pd.read_csv(path, dtype={"nim": str})
    df["nilai_akhir"] = (0.4 * df["nilai_uts"]) + (0.6 * df["nilai_uas"])
    return df


df = muat_data("data/nilai.csv")

# 2. Sidebar: Filter dinamis program studi
st.sidebar.header("Filter Data")
semua_prodi = sorted(df["prodi"].unique())
prodi_terpilih = st.sidebar.multiselect(
    "Program Studi",
    options=semua_prodi,
    default=semua_prodi,
)

# Terapkan filter
hasil = df[df["prodi"].isin(prodi_terpilih)]

st.title("Dasbor Analisis Nilai Mahasiswa")

if hasil.empty:
    st.warning("Tidak ada data untuk program studi yang dipilih. Silakan pilih minimal satu program studi.")
    st.stop()

# 3. KPI: Rata-rata, Nilai Tertinggi, dan Persentase Nilai Akhir >= 60
rata_rata = hasil["nilai_akhir"].mean()
nilai_tertinggi = hasil["nilai_akhir"].max()
persen_lulus = (hasil["nilai_akhir"] >= 60).mean() * 100

k1, k2, k3 = st.columns(3)
k1.metric("Rata-rata Nilai Akhir", f"{rata_rata:.2f}")
k2.metric("Nilai Akhir Tertinggi", f"{nilai_tertinggi:.2f}")
k3.metric("Persentase Nilai Akhir >= 60", f"{persen_lulus:.1f}%")

st.divider()

# 4. Visualisasi: Grafik Batang Rata-rata per Prodi & Histogram Nilai Akhir
kol_kiri, kol_kanan = st.columns(2)

with kol_kiri:
    st.subheader("Rata-rata Nilai Akhir per Program Studi")
    rata_prodi = (
        hasil.groupby("prodi", as_index=False)["nilai_akhir"]
        .mean()
        .rename(columns={"nilai_akhir": "rata_nilai_akhir"})
    )
    st.bar_chart(rata_prodi, x="prodi", y="rata_nilai_akhir")

with kol_kanan:
    st.subheader("Distribusi Nilai Akhir (Histogram)")
    jumlah_bin = st.slider("Jumlah kelompok (bin) histogram", min_value=4, max_value=10, value=6)
    cacah, tepi = np.histogram(hasil["nilai_akhir"], bins=jumlah_bin)
    label_bin = [
        f"{i + 1:02d}: {tepi[i]:.1f} - {tepi[i + 1]:.1f}"
        for i in range(len(cacah))
    ]
    df_hist = pd.DataFrame({"rentang_nilai": label_bin, "jumlah_mahasiswa": cacah})
    st.bar_chart(df_hist, x="rentang_nilai", y="jumlah_mahasiswa")

# 5. Tabel Data Mahasiswa Terfilter
st.subheader("Data Nilai Mahasiswa")
st.dataframe(hasil, hide_index=True)