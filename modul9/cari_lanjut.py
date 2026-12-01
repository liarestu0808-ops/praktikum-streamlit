import pandas as pd
import streamlit as st

st.set_page_config(page_title="Praktikum 9 - Pencarian Lanjutan", layout="wide")


@st.cache_data
def muat_data():
    df = pd.read_csv("data/penjualan.csv", parse_dates=["tanggal"])
    df["total"] = df["jumlah"] * df["harga_satuan"]
    return df


df = muat_data()
st.title("Pencarian Data Penjualan Lanjutan")

kata = st.text_input(
    "Kata kunci (pisahkan dengan koma untuk mencari salah satu)",
    placeholder="mis. buku, jakarta, mouse",
)
pilihan = ["Semua kolom teks", "produk", "kategori", "wilayah"]
kolom = st.selectbox("Cari pada kolom", pilihan)
persis = st.checkbox("Cocok persis per kata (huruf besar/kecil tidak dibedakan)")

harga_min = int(df["harga_satuan"].min())
harga_max = int(df["harga_satuan"].max())

if harga_min < harga_max:
    rentang_harga = st.slider(
        "Rentang harga satuan (Rp)",
        min_value=harga_min,
        max_value=harga_max,
        value=(harga_min, harga_max),
    )
else:
    rentang_harga = (harga_min, harga_max)
    st.caption(f"Harga satuan seragam: Rp {harga_min:,.0f}".replace(",", "."))

# Filter rentang harga terlebih dahulu
hasil = df[
    (df["harga_satuan"] >= rentang_harga[0])
    & (df["harga_satuan"] <= rentang_harga[1])
].copy()

# Filter kata kunci (bisa lebih dari satu, dipisahkan koma)
kata_kunci = [k.strip().lower() for k in kata.split(",") if k.strip()]
kolom_teks = ["produk", "kategori", "wilayah"]
daftar = kolom_teks if kolom == "Semua kolom teks" else [kolom]

if kata_kunci:
    cocok_gabungan = pd.Series(False, index=hasil.index)
    for kunci in kata_kunci:
        if persis:
            cocok_kata = hasil[daftar].apply(
                lambda s: s.astype(str).str.strip().str.lower() == kunci
            )
        else:
            cocok_kata = hasil[daftar].apply(
                lambda s: s.astype(str).str.contains(
                    kunci, case=False, na=False, regex=False
                )
            )
        cocok_gabungan = cocok_gabungan | cocok_kata.any(axis=1)
    hasil = hasil[cocok_gabungan]

st.metric("Jumlah hasil", f"{len(hasil)} baris")

if kata_kunci:
    st.caption("Kata kunci aktif: " + ", ".join(f"`{k}`" for k in kata_kunci))

if hasil.empty:
    st.warning("Tidak ada data yang cocok dengan filter yang dipilih.")
else:
    omzet = "Rp " + f"{hasil['total'].sum():,.0f}".replace(",", ".")
    st.metric("Total omzet hasil pencarian", omzet)
    st.dataframe(hasil, hide_index=True)

    csv_data = hasil.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Unduh Hasil (CSV)",
        data=csv_data,
        file_name="hasil_pencarian_penjualan.csv",
        mime="text/csv",
    )