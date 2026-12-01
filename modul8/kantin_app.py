import streamlit as st
import pandas as pd

# Konfigurasi halaman
st.set_page_config(page_title="Aplikasi Kasir Kantin Kampus", layout="centered")

# Inisialisasi penyimpanan transaksi pada st.session_state
if "daftar_pesanan" not in st.session_state:
    st.session_state.daftar_pesanan = []

# 1. SIDEBAR (Pengaturan Kasir & Reset Data)
with st.sidebar:
    st.header("Panel Kasir Kantin")
    nama_kasir = st.text_input("Nama Kasir Bertugas", placeholder="Masukkan nama")
    shift_kerja = st.selectbox("Shift Kerja", ["Pagi", "Siang"])
    
    st.divider()
    st.caption(f"Total Transaksi Masuk: {len(st.session_state.daftar_pesanan)} pesanan")
    
    if st.button("Reset Seluruh Transaksi", type="secondary", use_container_width=True):
        st.session_state.daftar_pesanan = []
        st.rerun()

# 2. JUDUL & INFORMASI SHIFT
st.title("Kasir Kantin Kampus")
st.caption("Aplikasi Pemesanan Makanan & Minuman")

# Validasi status kasir di area utama
if nama_kasir.strip() == "":
    st.warning("Perhatian: Nama kasir pada sidebar belum diisi. Silakan lengkapi.")
else:
    st.info(f"Kasir Bertugas: **{nama_kasir.strip()}** | Shift: **{shift_kerja}**")

st.divider()

# 3. FORMULIR PEMESANAN (st.form)
st.subheader("Formulir Pemesanan Baru")

# Daftar menu beserta harganya (minimal 5 menu)
daftar_menu = {
    "Nasi Goreng Spesial - Rp 15.000": 15000,
    "Ayam Geprek - Rp 10.000": 10000,
    "Mie Ayam - Rp 8.000": 8000,
    "Bakso - Rp 10.000": 10000,
    "Es Teh Manis - Rp 3.000": 3000,
    "Es Jeruk Peras - Rp 5.000": 5000,
}

with st.form(key="form_pemesanan", clear_on_submit=True):
    nama_pemesan = st.text_input("Nama Pemesan", placeholder="Nama")
    pilihan_menu = st.selectbox("Pilih Menu Makanan / Minuman", list(daftar_menu.keys()))
    jumlah_porsi = st.number_input("Jumlah Porsi", min_value=1, max_value=50, value=1, step=1)
    is_bungkus = st.checkbox("Bungkus / Take-away (+ Rp 2.000)")
    
    submitted = st.form_submit_button("Tambah Pesanan", type="primary")

# Logika validasi dan perhitungan setelah form dikirim
if submitted:
    if nama_pemesan.strip() == "":
        st.error("Gagal menambahkan pesanan: Nama pemesan tidak boleh kosong!")
    elif nama_kasir.strip() == "":
        st.warning("Pesanan tertahan: Isi nama kasir pada sidebar terlebih dahulu.")
    else:
        # Ekstrak nama menu bersih dan harga satuan
        nama_menu_bersih = pilihan_menu.split(" - ")[0]
        harga_satuan = daftar_menu[pilihan_menu]
        biaya_bungkus = 2000 if is_bungkus else 0
        subtotal = (harga_satuan * jumlah_porsi) + biaya_bungkus
        
        # Simpan transaksi valid ke st.session_state
        st.session_state.daftar_pesanan.append({
            "Kasir": nama_kasir.strip(),
            "Shift": shift_kerja,
            "Nama Pemesan": nama_pemesan.strip(),
            "Menu": nama_menu_bersih,
            "Harga Satuan": harga_satuan,
            "Porsi": jumlah_porsi,
            "Kemasan": "Bungkus (+Rp 2.000)" if is_bungkus else "Makan di Tempat",
            "Total Bayar": subtotal
        })
        st.success(f"Pesanan atas nama **{nama_pemesan.strip()}** (Rp {subtotal:,}) berhasil ditambahkan!")

# 4. REKAP PESANAN & TOTAL PENDAPATAN SHIFT
st.divider()
st.subheader(f"Rekap Transaksi — Shift {shift_kerja}")

# Filter transaksi sesuai shift yang sedang aktif dipilih di sidebar
pesanan_shift_ini = [
    item for item in st.session_state.daftar_pesanan if item["Shift"] == shift_kerja
]

if len(pesanan_shift_ini) > 0:
    df_pesanan = pd.DataFrame(pesanan_shift_ini)
    st.dataframe(df_pesanan, use_container_width=True)
    
    total_pendapatan = df_pesanan["Total Bayar"].sum()
    st.subheader(f"Total Pendapatan Shift {shift_kerja}: Rp {total_pendapatan:,}")
else:
    st.warning(f"Belum ada transaksi tercatat pada Shift {shift_kerja}.")