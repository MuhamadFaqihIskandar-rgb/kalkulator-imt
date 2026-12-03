import streamlit as st

# ---------- Pengaturan halaman ----------
st.set_page_config(page_title="Kalkulator IMT / BMI", page_icon="⚖️", layout="centered")

# ---------- Data standar kategori ----------
# Format: (batas atas IMT (tidak termasuk), nama kategori, jenis warna, saran)
STANDAR = {
    "Asia Pasifik (KMK 509/2025)": {
        "normal": (18.5, 23.0),
        "kategori": [
            (18.5, "Berat Badan Kurang", "info",
             "Penuhi gizi seimbang dan konsultasikan dengan tenaga kesehatan."),
            (23.0, "Normal", "success",
             "Pertahankan pola makan seimbang, aktif bergerak, dan tidur cukup."),
            (25.0, "Berat Badan Lebih", "warning",
             "Perbanyak sayur dan buah, kurangi gula dan gorengan, rutin berolahraga."),
            (30.0, "Obesitas I", "error",
             "Disarankan berkonsultasi dengan dokter atau ahli gizi."),
            (float("inf"), "Obesitas II", "error",
             "Segera berkonsultasi dengan dokter atau ahli gizi."),
        ],
    },
    "WHO Internasional": {
        "normal": (18.5, 25.0),
        "kategori": [
            (18.5, "Berat Badan Kurang", "info",
             "Penuhi gizi seimbang dan konsultasikan dengan tenaga kesehatan."),
            (25.0, "Normal", "success",
             "Pertahankan pola makan seimbang, aktif bergerak, dan tidur cukup."),
            (30.0, "Berat Badan Lebih", "warning",
             "Perbanyak sayur dan buah, kurangi gula dan gorengan, rutin berolahraga."),
            (float("inf"), "Obesitas", "error",
             "Disarankan berkonsultasi dengan dokter atau ahli gizi."),
        ],
    },
}


# ---------- Fungsi ----------
def hitung_imt(berat_kg, tinggi_cm):
    """IMT = berat (kg) / tinggi (m) kuadrat"""
    tinggi_m = tinggi_cm / 100
    return berat_kg / (tinggi_m ** 2)


def tentukan_kategori(imt, standar):
    for batas_atas, nama, jenis, saran in STANDAR[standar]["kategori"]:
        if imt < batas_atas:
            return nama, jenis, saran


def rentang_berat_normal(tinggi_cm, standar):
    tinggi_m = tinggi_cm / 100
    bawah, atas = STANDAR[standar]["normal"]
    return bawah * tinggi_m ** 2, (atas - 0.1) * tinggi_m ** 2


def tabel_kategori(standar):
    baris = ["| Kategori | IMT (kg/m²) |", "|---|---|"]
    batas_bawah = None
    for batas_atas, nama, _, _ in STANDAR[standar]["kategori"]:
        if batas_bawah is None:
            rentang = f"< {batas_atas}"
        elif batas_atas == float("inf"):
            rentang = f"≥ {batas_bawah}"
        else:
            rentang = f"{batas_bawah} – {batas_atas - 0.1:.1f}"
        baris.append(f"| {nama} | {rentang} |")
        batas_bawah = batas_atas
    return "\n".join(baris)


# ---------- Tampilan ----------
st.title("⚖️ Kalkulator Indeks Massa Tubuh (IMT / BMI)")
st.write("Hitung IMT dan ketahui kategori berat badan Anda. Khusus usia 18 tahun ke atas.")

standar = st.selectbox("Pilih standar kategori", list(STANDAR.keys()))

with st.form("form_imt"):
    nama = st.text_input("Nama")
    kolom1, kolom2 = st.columns(2)
    with kolom1:
        jenis_kelamin = st.radio("Jenis kelamin", ["Laki-laki", "Perempuan"])
        usia = st.number_input("Usia (tahun)", min_value=1, max_value=120, value=20)
    with kolom2:
        berat = st.number_input("Berat badan (kg)", min_value=20.0, max_value=300.0,
                                value=60.0, step=0.5)
        tinggi = st.number_input("Tinggi badan (cm)", min_value=100.0, max_value=250.0,
                                 value=165.0, step=0.5)
    tombol = st.form_submit_button("Hitung IMT")

if tombol:
    if usia < 18:
        st.warning("Kategori IMT dewasa tidak berlaku untuk usia di bawah 18 tahun. "
                   "Silakan konsultasikan dengan tenaga kesehatan.")
    else:
        # dibulatkan 1 angka agar kategori sesuai dengan angka yang tampil
        imt = round(hitung_imt(berat, tinggi), 1)
        kategori, jenis, saran = tentukan_kategori(imt, standar)
        bawah, atas = rentang_berat_normal(tinggi, standar)

        st.subheader(f"Hasil untuk {nama.strip() or 'Anda'}")
        k1, k2 = st.columns(2)
        k1.metric("Nilai IMT", f"{imt:.1f}")
        k2.metric("Rentang berat normal", f"{bawah:.1f} – {atas:.1f} kg")

        # st.success / st.info / st.warning / st.error
        getattr(st, jenis)(f"Kategori: **{kategori}**")
        st.write(f"**Saran:** {saran}")

        # batang indikator, skala IMT 10 sampai 40
        posisi = min(max((imt - 10) / 30, 0.0), 1.0)
        st.progress(posisi, text="Posisi IMT pada skala 10 – 40")

        laporan = (
            "HASIL PERHITUNGAN IMT\n"
            f"Nama          : {nama.strip() or '-'}\n"
            f"Jenis kelamin : {jenis_kelamin}\n"
            f"Usia          : {usia} tahun\n"
            f"Berat badan   : {berat} kg\n"
            f"Tinggi badan  : {tinggi} cm\n"
            f"Standar       : {standar}\n"
            f"IMT           : {imt:.1f}\n"
            f"Kategori      : {kategori}\n"
            f"Berat normal  : {bawah:.1f} - {atas:.1f} kg\n"
            f"Saran         : {saran}\n"
        )
        st.download_button("📥 Unduh hasil (.txt)", laporan, file_name="hasil_imt.txt")

with st.expander("📊 Tabel kategori IMT"):
    st.markdown(tabel_kategori(standar))
    st.write("Rumus: IMT = berat badan (kg) ÷ [tinggi badan (m)]²")

st.caption("IMT hanya alat skrining, bukan diagnosis. Hasilnya bisa kurang tepat untuk "
           "ibu hamil, atlet, atau orang berotot besar. | Tugas PTI 12")
