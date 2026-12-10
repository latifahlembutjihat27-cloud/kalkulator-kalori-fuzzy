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

x_berat = np.linspace(30, 120, 500)
berat_ringan = trapmf(x_berat, 30, 30, 45, 60)
berat_normal = trimf(x_berat, 50, 70, 90)
berat_berat = trapmf(x_berat, 80, 100, 120, 120)

x_aktivitas = np.linspace(1.2, 2.0, 500)
aktivitas_rendah = trapmf(x_aktivitas, 1.2, 1.2, 1.35, 1.5)
aktivitas_sedang = trimf(x_aktivitas, 1.4, 1.6, 1.8)
aktivitas_tinggi = trapmf(x_aktivitas, 1.7, 1.85, 2.0, 2.0)

x_kalori = np.linspace(1000, 4000, 1000)
kalori_rendah = trapmf(x_kalori, 1000, 1000, 1500, 2100)
kalori_sedang = trimf(x_kalori, 1800, 2500, 3200)
kalori_tinggi = trapmf(x_kalori, 2800, 3500, 4000, 4000)

aturan_fuzzy = [
    ("Ringan", "Rendah", "Rendah"),
    ("Ringan", "Sedang", "Sedang"),
    ("Ringan", "Tinggi", "Tinggi"),
    ("Normal", "Rendah", "Sedang"),
    ("Normal", "Sedang", "Sedang"),
    ("Normal", "Tinggi", "Tinggi"),
    ("Berat", "Rendah", "Rendah"),
    ("Berat", "Sedang", "Sedang"),
    ("Berat", "Tinggi", "Tinggi")
]

# ==========================================
# 3. PROSES FUZZY MAMDANI
# ==========================================
def proses_mamdani(berat, aktivitas):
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

    output_fuzzy = {
        "Rendah": kalori_rendah,
        "Sedang": kalori_sedang,
        "Tinggi": kalori_tinggi
    }

    hasil_agregasi = np.zeros_like(x_kalori)
    hasil_aturan = []

    for no, (b, a, k) in enumerate(aturan_fuzzy, start=1):
        alpha = min(mu_berat[b], mu_aktivitas[a])
        hasil_implikasi = np.minimum(alpha, output_fuzzy[k])
        hasil_agregasi = np.maximum(hasil_agregasi, hasil_implikasi)

        hasil_aturan.append({
            "Aturan": f"R{no}",
            "Kondisi": f"Berat {b} & Aktivitas {a}",
            "Output": f"Kalori {k}",
            "Alpha": round(alpha, 3)
        })

    penyebut = np.sum(hasil_agregasi)
    if penyebut == 0:
        return None, mu_berat, mu_aktivitas, hasil_agregasi, hasil_aturan

    hasil_akhir = np.sum(x_kalori * hasil_agregasi) / penyebut
    return hasil_akhir, mu_berat, mu_aktivitas, hasil_agregasi, hasil_aturan

# ==========================================
# 4. FORM INPUT SEDERHANA
# ==========================================
with st.container(border=True):
    col1, col2 = st.columns(2)
    with col1:
        berat = st.number_input("Berat Badan (kg)", 30.0, 120.0, 65.0, step=1.0)
    with col2:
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
    hasil, mu_berat, mu_aktivitas, agregasi, hasil_aturan = proses_mamdani(berat, aktivitas)

    if hasil is None:
        st.error("Perhitungan gagal menghasilkan aturan aktif.")
    else:
        # Tampilan Hasil Utama yang Bersih
        st.divider()
        st.metric(
            label="Kebutuhan Kalori Harian Anda",
            value=f"{hasil:,.0f} kkal",
            delta=f"Exact: {hasil:.2f} kkal/hari",
            delta_color="off"
        )

        # Detail Teknis & Grafik disembunyikan dalam Expander
        with st.expander("🔍 Lihat Detail Perhitungan & Grafik Fuzzy"):
            tab1, tab2, tab3 = st.tabs(["Fuzzifikasi", "Aturan IF-THEN", "Grafik"])

            with tab1:
                c1, c2 = st.columns(2)
                with c1:
                    st.markdown("**Berat Badan**")
                    for k, v in mu_berat.items():
                        st.write(f"- {k}: `{v:.3f}`")
                with c2:
                    st.markdown("**Aktivitas**")
                    for k, v in mu_aktivitas.items():
                        st.write(f"- {k}: `{v:.3f}`")

            with tab2:
                st.dataframe(hasil_aturan, use_container_width=True, hide_index=True)

            with tab3:
                # Grafik Hasil Akhir (Defuzzifikasi)
                fig, ax = plt.subplots(figsize=(7, 3.5))
                ax.plot(x_kalori, kalori_rendah, "--", label="Rendah", alpha=0.7)
                ax.plot(x_kalori, kalori_sedang, "--", label="Sedang", alpha=0.7)
                ax.plot(x_kalori, kalori_tinggi, "--", label="Tinggi", alpha=0.7)
                ax.fill_between(x_kalori, agregasi, alpha=0.3, color="orange", label="Agregasi")
                ax.axvline(hasil, color="red", linestyle=":", label=f"Hasil: {hasil:.0f} kkal")
                ax.set_xlabel("Kalori (kkal)")
                ax.set_ylabel("Derajat Keanggotaan")
                ax.set_ylim(0, 1.1)
                ax.legend(loc="upper right", fontsize="small")
                ax.grid(True, alpha=0.3)
                st.pyplot(fig)
                plt.close(fig)
