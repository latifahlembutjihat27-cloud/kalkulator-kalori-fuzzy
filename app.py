import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# ==========================================
# 1. KONFIGURASI WEBSITE
# ==========================================
st.set_page_config(
    page_title="Kalkulator Kalori",
    page_icon="🥗",
    layout="centered"
)

st.title("🥗 Kalkulator Kalori Harian")
st.caption("Estimasi kebutuhan kalori menggunakan metode Fuzzy Mamdani")

# ==========================================
# 2. FUNGSI KEANGGOTAAN & VARIABEL FUZZY
# ==========================================
def trimf(x, a, b, c):
    x = np.asarray(x, dtype=float)
    hasil = np.zeros_like(x)
    if a != b:
        mask = (x >= a) & (x <= b)
        hasil[mask] = (x[mask] - a) / (b - a)
    if b != c:
        mask = (x >= b) & (x <= c)
        hasil[mask] = (c - x[mask]) / (c - b)
    hasil[x == b] = 1
    return np.clip(hasil, 0, 1)

def trapmf(x, a, b, c, d):
    x = np.asarray(x, dtype=float)
    hasil = np.zeros_like(x)
    if a == b:
        hasil[x <= b] = 1
    else:
        mask = (x >= a) & (x < b)
        hasil[mask] = (x[mask] - a) / (b - a)
    hasil[(x >= b) & (x <= c)] = 1
    if c == d:
        hasil[x >= c] = 1
    else:
        mask = (x > c) & (x <= d)
        hasil[mask] = (d - x[mask]) / (d - c)
    return np.clip(hasil, 0, 1)

# Semesta Pembicaraan
x_berat = np.linspace(30, 120, 500)
x_tinggi = np.linspace(120, 220, 500)
x_usia = np.linspace(15, 80, 500)
x_aktivitas = np.linspace(1.2, 2.0, 500)
x_kalori = np.linspace(1000, 4000, 1000)

# Himpunan Output Kalori
kalori_rendah = trapmf(x_kalori, 1000, 1000, 1500, 2100)
kalori_sedang = trimf(x_kalori, 1800, 2500, 3200)
kalori_tinggi = trapmf(x_kalori, 2800, 3500, 4000, 4000)

# 27 Aturan Fuzzy: (Berat, Aktivitas, Usia) -> Kalori
aturan_fuzzy = [
    # Berat: Ringan
    ("Ringan", "Rendah", "Muda", "Rendah"),
    ("Ringan", "Rendah", "Dewasa", "Rendah"),
    ("Ringan", "Rendah", "Lansia", "Rendah"),
    ("Ringan", "Sedang", "Muda", "Sedang"),
    ("Ringan", "Sedang", "Dewasa", "Rendah"),
    ("Ringan", "Sedang", "Lansia", "Rendah"),
    ("Ringan", "Tinggi", "Muda", "Tinggi"),
    ("Ringan", "Tinggi", "Dewasa", "Sedang"),
    ("Ringan", "Tinggi", "Lansia", "Sedang"),
    
    # Berat: Normal
    ("Normal", "Rendah", "Muda", "Sedang"),
    ("Normal", "Rendah", "Dewasa", "Rendah"),
    ("Normal", "Rendah", "Lansia", "Rendah"),
    ("Normal", "Sedang", "Muda", "Sedang"),
    ("Normal", "Sedang", "Dewasa", "Sedang"),
    ("Normal", "Sedang", "Lansia", "Rendah"),
    ("Normal", "Tinggi", "Muda", "Tinggi"),
    ("Normal", "Tinggi", "Dewasa", "Tinggi"),
    ("Normal", "Tinggi", "Lansia", "Sedang"),
    
    # Berat: Berat
    ("Berat", "Rendah", "Muda", "Sedang"),
    ("Berat", "Rendah", "Dewasa", "Rendah"),
    ("Berat", "Rendah", "Lansia", "Rendah"),
    ("Berat", "Sedang", "Muda", "Tinggi"),
    ("Berat", "Sedang", "Dewasa", "Sedang"),
    ("Berat", "Sedang", "Lansia", "Sedang"),
    ("Berat", "Tinggi", "Muda", "Tinggi"),
    ("Berat", "Tinggi", "Dewasa", "Tinggi"),
    ("Berat", "Tinggi", "Lansia", "Sedang"),
]

def hitung_imt(berat, tinggi_cm):
    tinggi_m = tinggi_cm / 100.0
    return berat / (tinggi_m ** 2)

def kategori_imt(imt):
    if imt < 18.5:
        return "Kurus"
    elif imt < 25.0:
        return "Normal"
    elif imt < 30.0:
        return "Gemuk"
    return "Obesitas"

# ==========================================
# 3. PROSES FUZZY MAMDANI
# ==========================================
def proses_mamdani(berat, tinggi_cm, aktivitas, usia, jenis_kelamin):
    mu_berat = {
        "Ringan": float(trapmf(np.array([berat]), 30, 30, 45, 60)[0]),
        "Normal": float(trimf(np.array([berat]), 50, 70, 90)[0]),
        "Berat": float(trapmf(np.array([berat]), 80, 100, 120, 120)[0])
    }

    mu_aktivitas = {
        "Rendah": float(trapmf(np.array([aktivitas]), 1.2, 1.2, 1.35, 1.5)[0]),
        "Sedang": float(trimf(np.array([aktivitas]), 1.4, 1.6, 1.8)[0]),
        "Tinggi": float(trapmf(np.array([aktivitas]), 1.7, 1.85, 2.0, 2.0)[0])
    }

    mu_usia = {
        "Muda": float(trapmf(np.array([usia]), 15, 15, 25, 35)[0]),
        "Dewasa": float(trimf(np.array([usia]), 30, 45, 60)[0]),
        "Lansia": float(trapmf(np.array([usia]), 50, 65, 80, 80)[0])
    }

    output_fuzzy = {
        "Rendah": kalori_rendah,
        "Sedang": kalori_sedang,
        "Tinggi": kalori_tinggi
    }

    hasil_agregasi = np.zeros_like(x_kalori)
    hasil_aturan = []

    for no, (b, a, u, k) in enumerate(aturan_fuzzy, start=1):
        alpha = min(mu_berat[b], mu_aktivitas[a], mu_usia[u])
        hasil_implikasi = np.minimum(alpha, output_fuzzy[k])
        hasil_agregasi = np.maximum(hasil_agregasi, hasil_implikasi)

        if alpha > 0:
            hasil_aturan.append({
                "Aturan": f"R{no}",
                "Kondisi": f"Berat {b}, Aktivitas {a}, Usia {u}",
                "Output": f"Kalori {k}",
                "Alpha": round(alpha, 3)
            })

    penyebut = np.sum(hasil_agregasi)
    if penyebut == 0:
        return None, None, None, mu_berat, mu_aktivitas, mu_usia, hasil_agregasi, hasil_aturan

    hasil_mamdani = np.sum(x_kalori * hasil_agregasi) / penyebut

    # Penyesuaian Jenis Kelamin & Penyesuaian Halus Berbasis IMT (dari Tinggi Badan)
    faktor_jk = 1.0 if jenis_kelamin == "Laki-laki" else 0.90
    imt = hitung_imt(berat, tinggi_cm)
    faktor_imt = float(np.clip(1.0 + (imt - 22.0) * 0.01, 0.90, 1.10))
    hasil_akhir = hasil_mamdani * faktor_jk * faktor_imt

    info_tambahan = {"imt": imt, "kategori_imt": kategori_imt(imt), "faktor_imt": faktor_imt}
    return hasil_akhir, hasil_mamdani, info_tambahan, mu_berat, mu_aktivitas, mu_usia, hasil_agregasi, hasil_aturan

# ==========================================
# 4. FORM INPUT
# ==========================================
with st.container(border=True):
    col1, col2 = st.columns(2)
    with col1:
        jenis_kelamin = st.selectbox("Jenis Kelamin", ["Laki-laki", "Perempuan"])
        berat = st.number_input("Berat Badan (kg)", 30.0, 120.0, 65.0, step=1.0)
        tinggi_cm = st.number_input("Tinggi Badan (cm)", 120.0, 220.0, 170.0, step=1.0)
    with col2:
        usia = st.number_input("Usia (tahun)", 15, 80, 25, step=1)
        aktivitas_pilihan = st.selectbox(
            "Tingkat Aktivitas",
            ["Rendah (1.3)", "Sedang (1.6)", "Tinggi (1.9)"]
        )

    aktivitas = float(aktivitas_pilihan.split("(")[1].replace(")", ""))
    hitung = st.button("Hitung Kalori", type="primary", use_container_width=True)

# ==========================================
# 5. HASIL UTAMA & DETAIL TERSEMBUNYI
# ==========================================
if hitung:
    hasil, hasil_raw, info_tb, mu_berat, mu_aktivitas, mu_usia, agregasi, hasil_aturan = proses_mamdani(
        berat, tinggi_cm, aktivitas, usia, jenis_kelamin
    )

    if hasil is None:
        st.error("Perhitungan gagal menghasilkan aturan aktif.")
    else:
        st.divider()
        st.metric(
            label=f"Kebutuhan Kalori Harian ({jenis_kelamin}, {usia} thn, {tinggi_cm:.0f} cm)",
            value=f"{hasil:,.0f} kkal",
            delta=(
                f"Centroid: {hasil_raw:.2f} kkal | JK: {'100%' if jenis_kelamin == 'Laki-laki' else '90%'} | "
                f"IMT: {info_tb['imt']:.1f} ({info_tb['kategori_imt']}, x{info_tb['faktor_imt']:.2f})"
            ),
            delta_color="off"
        )

        with st.expander("🔍 Lihat Detail Perhitungan & Grafik Fuzzy"):
            tab1, tab2, tab3 = st.tabs(["Fuzzifikasi", "Aturan Aktif", "Grafik"])

            with tab1:
                c1, c2, c3 = st.columns(3)
                with c1:
                    st.markdown("**Berat Badan**")
                    for k, v in mu_berat.items():
                        st.write(f"- {k}: `{v:.3f}`")
                with c2:
                    st.markdown("**Aktivitas**")
                    for k, v in mu_aktivitas.items():
                        st.write(f"- {k}: `{v:.3f}`")
                with c3:
                    st.markdown("**Usia**")
                    for k, v in mu_usia.items():
                        st.write(f"- {k}: `{v:.3f}`")

                st.caption(
                    f"Tinggi Badan: {tinggi_cm:.0f} cm → IMT: {info_tb['imt']:.2f} "
                    f"({info_tb['kategori_imt']}), faktor penyesuaian: {info_tb['faktor_imt']:.2f}"
                )

            with tab2:
                st.caption("Menampilkan aturan dengan nilai derajat keanggotaan ($\\alpha > 0$):")
                st.dataframe(hasil_aturan, use_container_width=True, hide_index=True)

            with tab3:
                fig, ax = plt.subplots(figsize=(7, 3.5))
                ax.plot(x_kalori, kalori_rendah, "--", label="Rendah", alpha=0.7)
                ax.plot(x_kalori, kalori_sedang, "--", label="Sedang", alpha=0.7)
                ax.plot(x_kalori, kalori_tinggi, "--", label="Tinggi", alpha=0.7)
                ax.fill_between(x_kalori, agregasi, alpha=0.3, color="orange", label="Agregasi")
                ax.axvline(hasil_raw, color="gray", linestyle="--", label=f"Centroid: {hasil_raw:.0f} kkal")
                ax.axvline(hasil, color="red", linestyle=":", label=f"Akhir: {hasil:.0f} kkal")
                ax.set_xlabel("Kalori (kkal)")
                ax.set_ylabel("Derajat Keanggotaan")
                ax.set_ylim(0, 1.1)
                ax.legend(loc="upper right", fontsize="small")
                ax.grid(True, alpha=0.3)
                st.pyplot(fig)
                plt.close(fig)
