import streamlit as st

st.set_page_config(page_title="Kalkulator Sederhana", layout="centered")

st.title("Kalkulator Sederhana Streamlit")

# Input angka
angka1 = st.number_input("Masukkan angka pertama", value=0.0)
angka2 = st.number_input("Masukkan angka kedua", value=0.0)

# Pilihan operasi
opsi_operasi = ["+", "-", "x", ":", "pangkat"]
operasi = st.selectbox("Pilih Operasi Matematika", opsi_operasi)

# Tombol hitung
if st.button("Hitung"):
    hasil = None
    if operasi == "+":
        hasil = angka1 + angka2
    elif operasi == "-":
        hasil = angka1 - angka2
    elif operasi == "x":
        hasil = angka1 * angka2
    elif operasi == ":":
        if angka2 == 0:
            st.error("Kesalahan: Pembagian dengan nol tidak diperbolehkan!")
        else:
            hasil = angka1 / angka2
    elif operasi == "pangkat":
        hasil = angka1 ** angka2
        
    if hasil is not None:
        st.success(f"Hasil dari {angka1} {operasi} {angka2} = **{hasil}**")