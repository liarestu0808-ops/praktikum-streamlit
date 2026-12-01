import streamlit as st

# Konfigurasi halaman
st.set_page_config(page_title="Profil Mahasiswa", layout="centered")

st.title("Halaman Profil Mahasiswa")

# Form Input
nama = st.text_input("Nama Lengkap", placeholder="Masukkan nama Anda")
nim = st.text_input("NIM", placeholder="Masukkan NIM Anda")

opsi_prodi = [
    "Sains Data",
    "Informatika",
    "Sistem Informasi",
    "Teknik Komputer",
    "Matematika"
]
prodi = st.selectbox("Program Studi", opsi_prodi)

st.markdown("---")

# Menampilkan Hasil menggunakan st.columns dan st.metric
if nama or nim:
    st.subheader("Informasi Profil")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(label="Nama", value=nama if nama else "-")
    with col2:
        st.metric(label="NIM", value=nim if nim else "-")
    with col3:
        st.metric(label="Program Studi", value=prodi)
else:
    st.info("Silakan isi data diri Anda di atas untuk menampilkan profil.")