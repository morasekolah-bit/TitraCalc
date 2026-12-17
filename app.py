import streamlit as st
import pandas as pd
import math
from datetime import datetime

st.set_page_config(page_title="TitraCalc", page_icon="🧪", layout="wide")

# =========================================================
# DATA REFERENSI
# =========================================================
JENIS_TITRASI = [
    "Asam-basa",
    "Permanganometri",
    "Kompleksometri",
    "Argentometri",
]

INDIKATOR = {
    "Asam-basa": [
        ("Fenolftalein (PP)", "8,2–10,0", "Umumnya untuk titrasi asam lemah–basa kuat."),
        ("Metil jingga", "3,1–4,4", "Umumnya untuk titrasi asam kuat–basa lemah."),
        ("Bromtimol biru (BTB)", "6,0–7,6", "Dapat digunakan ketika titik akhir berada dekat pH netral."),
    ],
    "Permanganometri": [
        ("KMnO₄ sebagai indikator sendiri", "Tidak berlaku", "Warna merah muda pucat permanen menandai titik akhir; indikator tambahan umumnya tidak diperlukan."),
    ],
    "Kompleksometri": [
        ("Eriochrome Black T (EBT)", "Sekitar pH 10", "Umum digunakan pada titrasi kesadahan atau ion logam tertentu dengan EDTA."),
        ("Mureksida", "Sekitar pH 12", "Dapat digunakan untuk penetapan kalsium pada kondisi basa."),
    ],
    "Argentometri": [
        ("Kalium kromat (metode Mohr)", "Sekitar pH 6,5–10", "Digunakan untuk titrasi klorida/bromida dengan AgNO₃."),
        ("Indikator adsorpsi (metode Fajans)", "Bergantung sistem; umumnya mendekati netral", "Pemilihan indikator disesuaikan dengan ion dan kondisi titrasi."),
        ("Besi(III) (metode Volhard)", "Suasana asam", "Digunakan untuk mendeteksi kelebihan ion tiosianat melalui kompleks berwarna."),
    ],
}

def hitung_rata_rata(data):
    return sum(data) / len(data) if data else 0.0

def hitung_sd(data):
    if len(data) < 2:
        return 0.0
    rata = hitung_rata_rata(data)
    jumlah_kuadrat = 0.0
    for nilai in data:
        jumlah_kuadrat += (nilai - rata) ** 2
    return math.sqrt(jumlah_kuadrat / (len(data) - 1))

def hitung_rsd(data):
    rata = hitung_rata_rata(data)
    if len(data) < 2 or rata == 0:
        return 0.0
    return hitung_sd(data) / abs(rata) * 100

def interpretasi_rsd(rsd, jumlah_data):
    if jumlah_data < 2:
        return "Belum dapat dinilai: diperlukan minimal dua ulangan."
    if rsd < 2:
        return "Presisi baik (pedoman praktis; sesuaikan dengan metode dan ketentuan laboratorium)."
    elif rsd <= 5:
        return "Presisi cukup/sedang; periksa konsistensi pembacaan titik akhir."
    else:
        return "Presisi rendah; evaluasi teknik titrasi, pembacaan buret, homogenitas sampel, dan titik akhir."

def statistik(data):
    return {
        "rata_rata": hitung_rata_rata(data),
        "sd": hitung_sd(data),
        "rsd": hitung_rsd(data),
        "interpretasi": interpretasi_rsd(hitung_rsd(data), len(data)),
    }

def format_angka(nilai, digit=4):
    return f"{nilai:,.{digit}f}".replace(",", "_").replace(".", ",").replace("_", ".")

# =========================================================
# TAMPILAN
# =========================================================
st.title("🧪 TitraCalc")
st.caption("Kalkulator titrasi untuk standardisasi titran, penetapan kadar, dan evaluasi presisi.")

with st.sidebar:
    st.header("Pengaturan analisis")
    jenis = st.selectbox("Jenis titrasi", JENIS_TITRASI)
    jumlah_ulangan = st.radio("Jumlah ulangan", [2, 3], horizontal=True)
    st.divider()
    st.subheader("Rekomendasi indikator")
    for nama, rentang, catatan in INDIKATOR[jenis]:
        st.markdown(f"**{nama}**  \nRentang: {rentang}  \n{catatan}")
    st.divider()
    st.caption("Catatan: rekomendasi indikator bersifat umum. Sesuaikan dengan analit, titran, pH, dan prosedur praktikum.")

tab_std, tab_kadar, tab_riwayat, tab_rumus = st.tabs(
    ["Standardisasi titran", "Penetapan kadar", "Riwayat & grafik", "Rumus & petunjuk"]
)

if "riwayat" not in st.session_state:
    st.session_state.riwayat = []

# =========================================================
# TAB 1: STANDARDISASI
# =========================================================
with tab_std:
    st.subheader("Standardisasi titran")
    st.write("Masukkan massa standar primer, faktor pengenceran/penyiapan standar, BE standar, dan volume titran tiap ulangan.")
    c1, c2, c3 = st.columns(3)
    with c1:
        massa_standar = st.number_input("Massa standar primer (mg)", min_value=0.0001, value=100.0, step=1.0, format="%.4f", key="massa_standar")
    with c2:
        fp_standar = st.number_input("Faktor pengenceran/standar", min_value=0.0001, value=1.0, step=0.1, format="%.4f", key="fp_standar")
    with c3:
        be_standar = st.number_input("BE standar (mg/mgrek)", min_value=0.0001, value=53.0, step=0.1, format="%.4f", key="be_standar")
    valensi_titran = st.number_input("Valensi titran", min_value=1, max_value=10, value=1, step=1, key="valensi_titran")
    st.markdown("**Volume titran untuk setiap ulangan (mL)**")
    kolom = st.columns(jumlah_ulangan)
    volume_std = []
    for i in range(jumlah_ulangan):
        with kolom[i]:
            volume_std.append(st.number_input(f"Ulangan {i+1}", min_value=0.0001, value=20.0, step=0.1, format="%.4f", key=f"vstd_{jumlah_ulangan}_{i}"))

    if st.button("Hitung standardisasi", type="primary", key="hitung_std"):
        normalitas_std = []
        for volume in volume_std:
            normalitas_std.append(massa_standar / (fp_standar * be_standar * volume))
        hasil_stat = statistik(normalitas_std)
        molaritas = hasil_stat["rata_rata"] / valensi_titran
        st.success("Perhitungan standardisasi selesai.")
        a, b, c, d = st.columns(4)
        a.metric("Normalitas rata-rata", f"{hasil_stat['rata_rata']:.6f} N")
        b.metric("Molaritas titran", f"{molaritas:.6f} M")
        c.metric("SD normalitas", f"{hasil_stat['sd']:.6f}")
        d.metric("%RSD normalitas", f"{hasil_stat['rsd']:.3f}%")
        tabel = pd.DataFrame({
            "Ulangan": [f"Ulangan {i+1}" for i in range(jumlah_ulangan)],
            "Volume titran (mL)": volume_std,
            "Normalitas (N)": normalitas_std,
            "Molaritas (M)": [n / valensi_titran for n in normalitas_std],
        })
        st.dataframe(tabel, use_container_width=True, hide_index=True)
        st.info(hasil_stat["interpretasi"])
        st.session_state["hasil_standardisasi"] = {
            "normalitas": hasil_stat["rata_rata"],
            "molaritas": molaritas,
        }

# =========================================================
# TAB 2: PENETAPAN KADAR
# =========================================================
with tab_kadar:
    st.subheader("Penetapan kadar analit")
    st.write("Gunakan normalitas titran hasil standardisasi atau masukkan nilai normalitas yang sudah diketahui.")
    sumber_n = st.radio("Sumber normalitas titran", ["Gunakan hasil standardisasi", "Input manual"], horizontal=True)
    if sumber_n == "Gunakan hasil standardisasi":
        hasil_std = st.session_state.get("hasil_standardisasi")
        if hasil_std:
            normalitas_titran = st.number_input("Normalitas titran (N)", min_value=0.000001, value=float(hasil_std["normalitas"]), format="%.6f", key="n_dari_std")
        else:
            st.warning("Belum ada hasil standardisasi pada sesi ini. Lakukan standardisasi terlebih dahulu atau pilih input manual.")
            normalitas_titran = st.number_input("Normalitas titran (N)", min_value=0.000001, value=0.1, format="%.6f", key="n_manual_fallback")
    else:
        normalitas_titran = st.number_input("Normalitas titran (N)", min_value=0.000001, value=0.1, format="%.6f", key="n_manual")

    c1, c2, c3 = st.columns(3)
    with c1:
        bentuk_kadar = st.selectbox("Bentuk pelaporan kadar", ["% b/b", "% b/v"])
    with c2:
        blanko = st.number_input("Volume blanko (mL)", min_value=0.0, value=0.0, step=0.1, format="%.4f")
    with c3:
        fp_analit = st.number_input("Faktor pengenceran analit", min_value=0.0001, value=1.0, step=0.1, format="%.4f")

    c4, c5 = st.columns(2)
    with c4:
        be_analit = st.number_input("BE analit (mg/mgrek)", min_value=0.0001, value=50.0, step=0.1, format="%.4f")
    with c5:
        if bentuk_kadar == "% b/b":
            jumlah_sampel = st.number_input("Massa sampel (mg)", min_value=0.0001, value=1000.0, step=10.0, format="%.4f")
        else:
            jumlah_sampel = st.number_input("Volume sampel (mL)", min_value=0.0001, value=10.0, step=0.1, format="%.4f")

    st.markdown(f"**Volume titrasi sampel untuk {jumlah_ulangan} ulangan (mL)**")
    kolom_kadar = st.columns(jumlah_ulangan)
    volume_analit = []
    for i in range(jumlah_ulangan):
        with kolom_kadar[i]:
            volume_analit.append(st.number_input(f"Ulangan {i+1}", min_value=0.0, value=20.0, step=0.1, format="%.4f", key=f"vanalit_{jumlah_ulangan}_{i}"))

    nama_analisis = st.text_input("Nama/kode analisis untuk riwayat", value=f"{jenis} - {datetime.now().strftime('%d/%m/%Y')}")
    if st.button("Hitung kadar analit", type="primary", key="hitung_kadar"):
        volume_koreksi = [v - blanko for v in volume_analit]
        if any(v < 0 for v in volume_koreksi):
            st.error("Volume sampel tidak boleh lebih kecil daripada volume blanko.")
        else:
            hasil_kadar = []
            for v in volume_koreksi:
                pembilang = v * normalitas_titran * be_analit * fp_analit
                if bentuk_kadar == "% b/b":
                    kadar = (pembilang / jumlah_sampel) * 100
                else:
                    kadar = (pembilang / (jumlah_sampel * 1000)) * 100
                hasil_kadar.append(kadar)
            hasil_stat_kadar = statistik(hasil_kadar)
            st.success("Perhitungan kadar selesai.")
            a, b, c, d = st.columns(4)
            a.metric("Kadar rata-rata", f"{hasil_stat_kadar['rata_rata']:.4f}%")
            b.metric("Standar deviasi", f"{hasil_stat_kadar['sd']:.4f}")
            c.metric("%RSD", f"{hasil_stat_kadar['rsd']:.3f}%")
            d.metric("Jumlah ulangan", str(jumlah_ulangan))
            tabel_kadar = pd.DataFrame({
                "Ulangan": [f"Ulangan {i+1}" for i in range(jumlah_ulangan)],
                "Volume titrasi (mL)": volume_analit,
                "Volume blanko (mL)": [blanko] * jumlah_ulangan,
                "Volume terkoreksi (mL)": volume_koreksi,
                f"Kadar ({bentuk_kadar})": hasil_kadar,
            })
            st.dataframe(tabel_kadar, use_container_width=True, hide_index=True)
            st.info(hasil_stat_kadar["interpretasi"])
            if st.button("Simpan hasil ke riwayat", key="simpan_riwayat"):
                catatan = {
                    "Waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "Nama analisis": nama_analisis,
                    "Jenis titrasi": jenis,
                    "Bentuk kadar": bentuk_kadar,
                    "Rata-rata kadar (%)": hasil_stat_kadar["rata_rata"],
                    "SD": hasil_stat_kadar["sd"],
                    "%RSD": hasil_stat_kadar["rsd"],
                }
                st.session_state.riwayat.append(catatan)
                st.success("Hasil berhasil disimpan ke riwayat.")
            st.session_state["hasil_kadar_terakhir"] = {
                "nama": nama_analisis,
                "jenis": jenis,
                "bentuk": bentuk_kadar,
                "hasil": hasil_kadar,
            }

# =========================================================
# TAB 3: RIWAYAT DAN GRAFIK
# =========================================================
with tab_riwayat:
    st.subheader("Riwayat hasil analisis")
    if st.session_state.riwayat:
        df_riwayat = pd.DataFrame(st.session_state.riwayat)
        st.dataframe(df_riwayat, use_container_width=True, hide_index=True)
        csv = df_riwayat.to_csv(index=False).encode("utf-8-sig")
        st.download_button("⬇️ Unduh riwayat sebagai CSV", data=csv, file_name="riwayat_titracalc.csv", mime="text/csv")
        st.markdown("**Grafik perbandingan antar analisis**")
        chart_df = df_riwayat[["Nama analisis", "Rata-rata kadar (%)"]].set_index("Nama analisis")
        st.bar_chart(chart_df)
        if st.button("Hapus seluruh riwayat", type="secondary"):
            st.session_state.riwayat = []
            st.rerun()
    else:
        st.info("Belum ada hasil tersimpan. Hitung kadar, lalu tekan 'Simpan hasil ke riwayat'.")

    hasil_terakhir = st.session_state.get("hasil_kadar_terakhir")
    if hasil_terakhir:
        st.markdown("**Grafik perbandingan ulangan analisis terakhir**")
        df_ulangan = pd.DataFrame({
            "Ulangan": [f"Ulangan {i+1}" for i in range(len(hasil_terakhir["hasil"]))],
            "Kadar (%)": hasil_terakhir["hasil"],
        }).set_index("Ulangan")
        st.bar_chart(df_ulangan)

# =========================================================
# TAB 4: RUMUS DAN PETUNJUK
# =========================================================
with tab_rumus:
    st.subheader("Rumus yang digunakan")
    st.markdown("""
    **1. Berat ekuivalen (BE)**

    `BE = Mr / valensi`

    **2. Normalitas titran hasil standardisasi**

    `N titran = massa standar (mg) / (fp standar × BE × V titran (mL))`

    **3. Molaritas titran**

    `M titran = N titran / valensi titran`

    **4. Kadar analit (% b/b)**

    `Kadar = ((V sampel − V blanko) × N × BE × fp) / massa sampel (mg) × 100`

    **5. Kadar analit (% b/v)**

    `Kadar = ((V sampel − V blanko) × N × BE × fp) / (volume sampel (mL) × 1000) × 100`

    **6. Rata-rata**

    `Rata-rata = jumlah seluruh data / n`

    **7. Standar deviasi sampel**

    `SD = √[Σ(x − rata-rata)² / (n − 1)]`

    **8. Persen relative standard deviation**

    `%RSD = (SD / |rata-rata|) × 100`
    """)
    st.warning("Pastikan satuan massa, BE, volume, faktor pengenceran, dan valensi sesuai dengan prosedur praktikum. Aplikasi mengikuti bentuk rumus yang diberikan pada spesifikasi TitraCalc.")
    st.subheader("Penjelasan singkat kode")
    st.markdown("""
    - **Tipe data:** angka (`float`/`int`), teks (`str`), dan nilai benar/salah.
    - **Percabangan `if/elif/else`:** memilih rumus % b/b atau % b/v serta memberikan interpretasi %RSD.
    - **Perulangan `for`:** menghitung normalitas dan kadar pada setiap ulangan.
    - **Senarai (list):** menyimpan volume dan hasil setiap ulangan.
    - **Tupel (tuple):** menyimpan pasangan nama indikator dan rentang pH.
    - **Kamus (dictionary):** menyimpan rekomendasi indikator dan data riwayat.
    - **Fungsi:** memisahkan perhitungan rata-rata, SD, %RSD, dan interpretasi agar kode mudah digunakan kembali.
    """)

st.divider()
st.caption("TitraCalc • Aplikasi pembelajaran analisis titrimetri • Periksa kembali hasil dengan perhitungan manual dan SOP laboratorium.")
