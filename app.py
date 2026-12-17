import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="TitraCalc", page_icon="🧪", layout="wide")

# =========================================================
# DATA METODE DAN REKOMENDASI INDIKATOR
# =========================================================
METODE = [
    "Asam-basa",
    "Permanganometri",
    "Iodometri",
    "Kompleksometri",
    "Argentometri",
]

PANDUAN_METODE = {
    "Asam-basa": {
        "titran": "Asam atau basa standar (misalnya HCl atau NaOH)",
        "faktor": "Faktor ekivalen titran mengikuti jumlah H+ atau OH- yang bereaksi.",
        "contoh": "HCl = 1; H2SO4 = 2; NaOH = 1; Ba(OH)2 = 2.",
        "indikator": [
            ("Fenolftalein (PP)", "8,2–10,0"),
            ("Metil jingga", "3,1–4,4"),
            ("Bromtimol biru (BTB)", "6,0–7,6"),
        ],
    },
    "Permanganometri": {
        "titran": "Kalium permanganat (KMnO₄)",
        "faktor": "Faktor ekivalen KMnO₄ bergantung pada suasana reaksi.",
        "contoh": "Asam = 5; netral = 3; basa kuat = 1. Pastikan sesuai reaksi praktikum.",
        "indikator": [("KMnO₄ sebagai indikator sendiri", "Tidak berlaku; titik akhir merah muda pucat permanen")],
    },
    "Iodometri": {
        "titran": "Natrium tiosulfat (Na₂S₂O₃)",
        "faktor": "Dalam reaksi iodometri umum, 1 mol tiosulfat setara dengan 1 ekivalen.",
        "contoh": "Na₂S₂O₃ umumnya memiliki faktor ekivalen 1.",
        "indikator": [("Amilum", "Ditambahkan mendekati titik akhir; membentuk warna biru dengan iodin")],
    },
    "Kompleksometri": {
        "titran": "EDTA",
        "faktor": "Untuk kompleksasi EDTA dengan ion logam umumnya digunakan perbandingan 1:1.",
        "contoh": "EDTA umumnya memiliki faktor ekivalen 1 untuk kompleksasi ion logam.",
        "indikator": [
            ("Eriochrome Black T (EBT)", "Sekitar pH 10"),
            ("Mureksida", "Sekitar pH 12"),
        ],
    },
    "Argentometri": {
        "titran": "Perak nitrat (AgNO₃)",
        "faktor": "Faktor ekivalen ditentukan dari muatan ion dan stoikiometri reaksi pengendapan.",
        "contoh": "AgNO₃ umumnya memiliki faktor ekivalen 1.",
        "indikator": [
            ("Kalium kromat (metode Mohr)", "Sekitar pH 6,5–10"),
            ("Indikator adsorpsi (metode Fajans)", "Bergantung sistem"),
            ("Besi(III) (metode Volhard)", "Suasana asam"),
        ],
    },
}

def hitung_rata_rata(data):
    """Menghitung rata-rata hanya dari data yang diisi."""
    return sum(data) / len(data) if data else None

def hitung_normalitas(massa_standar, fp_standar, be_standar, volume_titran):
    """Normalitas berdasarkan persamaan standardisasi pada spesifikasi."""
    return massa_standar / (fp_standar * be_standar * volume_titran)

def hitung_kadar(volume_titran, blanko, normalitas, be_analit, fp, jumlah_sampel, bentuk):
    """Menghitung kadar dengan rumus % b/b atau % b/v."""
    volume_koreksi = volume_titran - blanko
    if volume_koreksi < 0:
        raise ValueError("Volume titrasi tidak boleh lebih kecil daripada volume blanko.")
    pembilang = volume_koreksi * normalitas * be_analit * fp
    if bentuk == "% b/b":
        return (pembilang / jumlah_sampel) * 100
    else:
        return (pembilang / (jumlah_sampel * 1000)) * 100

def format_desimal(nilai, digit=5):
    if nilai is None:
        return "-"
    return f"{nilai:.{digit}f}"

def nilai_opsional(label, key, bantuan=None):
    return st.number_input(
        label, min_value=0.0, value=0.0, step=0.1,
        format="%.4f", key=key,
        help=bantuan or "Isi 0 jika ulangan ini tidak digunakan."
    )

# =========================================================
# SESSION STATE
# =========================================================
if "data_standardisasi" not in st.session_state:
    st.session_state.data_standardisasi = []
if "data_analit" not in st.session_state:
    st.session_state.data_analit = []
if "hasil_standardisasi_aktif" not in st.session_state:
    st.session_state.hasil_standardisasi_aktif = None

# =========================================================
# HEADER DAN SIDEBAR
# =========================================================
st.title("🧪 TitraCalc")
st.caption("Kalkulator analisis titrimetri: standardisasi titran dan penetapan kadar analit.")

with st.sidebar:
    st.header("Pengaturan metode")
    metode = st.selectbox("Pilih jenis titrasi", METODE)
    info = PANDUAN_METODE[metode]
    st.markdown(f"**Titran umum:** {info['titran']}")
    st.markdown(f"**Ketentuan faktor ekivalen:** {info['faktor']}")
    st.caption(info["contoh"])
    st.divider()
    st.subheader("Rekomendasi indikator")
    for nama, rentang in info["indikator"]:
        st.markdown(f"- **{nama}** — {rentang}")
    st.caption("Pemilihan indikator dan faktor ekivalen harus disesuaikan dengan reaksi serta SOP praktikum.")

tab_std, tab_kadar, tab_data, tab_rumus = st.tabs([
    "Standardisasi titran",
    "Penetapan kadar",
    "Data hasil perhitungan",
    "Rumus & petunjuk",
])

# =========================================================
# TAB STANDARDISASI
# =========================================================
with tab_std:
    st.subheader(f"Standardisasi titran — {metode}")
    st.write("Tersedia dua kolom ulangan. Isi satu atau keduanya; kolom bernilai 0 akan diabaikan.")
    c1, c2, c3 = st.columns(3)
    with c1:
        massa1 = st.number_input("Bobot standar ulangan 1 (mg)", min_value=0.0, value=100.0, step=1.0, key="std_massa1")
    with c2:
        volume1 = st.number_input("Volume titrasi ulangan 1 (mL)", min_value=0.0, value=20.0, step=0.1, key="std_vol1")
    with c3:
        fp_standar = st.number_input("Faktor pengenceran standar", min_value=0.0001, value=1.0, step=0.1, key="std_fp")

    c4, c5, c6 = st.columns(3)
    with c4:
        massa2 = st.number_input("Bobot standar ulangan 2 (mg)", min_value=0.0, value=0.0, step=1.0, key="std_massa2", help="Biarkan 0 jika hanya menggunakan satu ulangan.")
    with c5:
        volume2 = st.number_input("Volume titrasi ulangan 2 (mL)", min_value=0.0, value=0.0, step=0.1, key="std_vol2", help="Biarkan 0 jika hanya menggunakan satu ulangan.")
    with c6:
        be_standar = st.number_input("BE standar (mg/ekivalen)", min_value=0.0001, value=53.0, step=0.1, key="std_be")

    faktor_ekivalen_titran = st.number_input(
        "Faktor ekivalen titran untuk konversi N ke M",
        min_value=1, max_value=10, value=1, step=1, key="std_nfactor",
        help="Contoh: KMnO₄ dalam suasana asam = 5; Na₂S₂O₃ = 1; EDTA = 1; AgNO₃ = 1. Sesuaikan dengan reaksi."
    )
    nama_titran = st.text_input("Nama titran", value=info["titran"], key="std_nama_titran")

    if st.button("Hitung standardisasi", type="primary"):
        pasangan = [(massa1, volume1), (massa2, volume2)]
        baris = []
        normalitas = []
        normalitas_per_ulangan = {1: None, 2: None}
        for nomor, (massa, volume) in enumerate(pasangan, start=1):
            if massa > 0 and volume > 0:
                n = hitung_normalitas(massa, fp_standar, be_standar, volume)
                normalitas.append(n)
                normalitas_per_ulangan[nomor] = n
                baris.append({
                    "Ulangan": nomor,
                    "Bobot standar (mg)": massa,
                    "Volume titrasi (mL)": volume,
                    "Konsentrasi (N)": n,
                })
            elif massa > 0 or volume > 0:
                st.error(f"Ulangan {nomor}: bobot standar dan volume titrasi harus sama-sama diisi.")
                baris = []
                normalitas = []
                break

        if normalitas:
            n_rata = hitung_rata_rata(normalitas)
            m_rata = n_rata / faktor_ekivalen_titran
            df = pd.DataFrame(baris)
            df.loc[len(df)] = {
                "Ulangan": "Rata-rata",
                "Bobot standar (mg)": "-",
                "Volume titrasi (mL)": "-",
                "Konsentrasi (N)": n_rata,
            }
            st.success("Standardisasi berhasil dihitung.")
            st.dataframe(df, use_container_width=True, hide_index=True)
            x, y = st.columns(2)
            x.metric("Normalitas rata-rata", f"{n_rata:.6f} N")
            y.metric("Molaritas rata-rata", f"{m_rata:.6f} M")
            st.session_state.hasil_standardisasi_aktif = {
                "metode": metode,
                "titran": nama_titran,
                "normalitas": n_rata,
                "molaritas": m_rata,
                "faktor_ekivalen": faktor_ekivalen_titran,
            }
            st.session_state.data_standardisasi.append({
                "Waktu": datetime.now().strftime("%d-%m-%Y %H:%M"),
                "Metode": metode,
                "Nama titran": nama_titran,
                "Bobot standar ulangan 1 (mg)": massa1 if volume1 > 0 else None,
                "Volume titrasi ulangan 1 (mL)": volume1 if massa1 > 0 else None,
                "Konsentrasi ulangan 1 (N)": normalitas_per_ulangan[1],
                "Bobot standar ulangan 2 (mg)": massa2 if volume2 > 0 else None,
                "Volume titrasi ulangan 2 (mL)": volume2 if massa2 > 0 else None,
                "Konsentrasi ulangan 2 (N)": normalitas_per_ulangan[2],
                "Normalitas rata-rata (N)": n_rata,
                "Molaritas rata-rata (M)": m_rata,
            })
        else:
            st.warning("Isi minimal satu pasangan bobot standar dan volume titrasi yang lebih besar dari 0.")

    if st.session_state.hasil_standardisasi_aktif:
        aktif = st.session_state.hasil_standardisasi_aktif
        st.info(f"Standardisasi aktif: {aktif['titran']} = {aktif['normalitas']:.6f} N atau {aktif['molaritas']:.6f} M.")

# =========================================================
# TAB PENETAPAN KADAR
# =========================================================
with tab_kadar:
    st.subheader(f"Penetapan kadar analit — {metode}")
    st.write("Isi ulangan pertama saja atau kedua ulangan. Ulangan dengan volume titrasi 0 tidak dihitung dalam rata-rata.")
    sumber = st.radio("Sumber normalitas titran", ["Gunakan hasil standardisasi terakhir", "Masukkan normalitas manual"], horizontal=True)
    if sumber == "Gunakan hasil standardisasi terakhir":
        hasil_std = st.session_state.hasil_standardisasi_aktif
        if hasil_std:
            normalitas_analit = st.number_input("Normalitas titran (N)", min_value=0.000001, value=float(hasil_std["normalitas"]), format="%.6f", key="kadar_n_hasil_std")
        else:
            st.warning("Belum ada hasil standardisasi. Masukkan normalitas secara manual atau hitung standardisasi terlebih dahulu.")
            normalitas_analit = st.number_input("Normalitas titran (N)", min_value=0.000001, value=0.1, format="%.6f", key="kadar_n_fallback")
    else:
        normalitas_analit = st.number_input("Normalitas titran (N)", min_value=0.000001, value=0.1, format="%.6f", key="kadar_n_manual")

    bentuk = st.selectbox("Bentuk pelaporan kadar", ["% b/b", "% b/v"])
    a, b, c = st.columns(3)
    with a:
        blanko = st.number_input("Volume blanko (mL)", min_value=0.0, value=0.0, step=0.1, key="kadar_blanko")
    with b:
        fp_analit = st.number_input("Faktor pengenceran analit", min_value=0.0001, value=1.0, step=0.1, key="kadar_fp")
    with c:
        be_analit = st.number_input("BE analit (mg/ekivalen)", min_value=0.0001, value=50.0, step=0.1, key="kadar_be")

    if bentuk == "% b/b":
        jumlah_sampel = st.number_input("Bobot contoh/sampel (mg)", min_value=0.0001, value=1000.0, step=10.0, key="kadar_sampel_bb")
        label_contoh = "Bobot contoh (mg)"
    else:
        jumlah_sampel = st.number_input("Volume contoh/sampel (mL)", min_value=0.0001, value=10.0, step=0.1, key="kadar_sampel_bv")
        label_contoh = "Volume contoh (mL)"

    st.markdown("**Volume titrasi contoh (mL)**")
    q1, q2 = st.columns(2)
    with q1:
        vol_analit1 = st.number_input("Ulangan 1", min_value=0.0, value=20.0, step=0.1, key="kadar_vol1")
    with q2:
        vol_analit2 = st.number_input("Ulangan 2 (opsional)", min_value=0.0, value=0.0, step=0.1, key="kadar_vol2", help="Biarkan 0 jika hanya menggunakan satu ulangan.")

    nama_analisis = st.text_input("Nama/kode analisis", value=f"{metode} - {datetime.now().strftime('%d/%m/%Y')}", key="kadar_nama")

    if st.button("Hitung kadar analit", type="primary"):
        volume_terisi = [v for v in [vol_analit1, vol_analit2] if v > 0]
        if not volume_terisi:
            st.error("Masukkan minimal satu volume titrasi yang lebih besar dari 0.")
        else:
            try:
                kadar = [hitung_kadar(v, blanko, normalitas_analit, be_analit, fp_analit, jumlah_sampel, bentuk) for v in volume_terisi]
                rata_kadar = hitung_rata_rata(kadar)
                kadar_per_ulangan = {1: None, 2: None}
                baris_kadar = []
                nomor_asli = [i for i, v in enumerate([vol_analit1, vol_analit2], start=1) if v > 0]
                for nomor, v, hasil in zip(nomor_asli, volume_terisi, kadar):
                    kadar_per_ulangan[nomor] = hasil
                    baris_kadar.append({
                        "Ulangan": nomor,
                        label_contoh: jumlah_sampel,
                        "Volume titrasi (mL)": v,
                        "Volume blanko (mL)": blanko,
                        f"Kadar ({bentuk})": hasil,
                    })
                baris_kadar.append({
                    "Ulangan": "Rata-rata",
                    label_contoh: jumlah_sampel,
                    "Volume titrasi (mL)": "-",
                    "Volume blanko (mL)": blanko,
                    f"Kadar ({bentuk})": rata_kadar,
                })
                st.success("Perhitungan kadar selesai.")
                st.dataframe(pd.DataFrame(baris_kadar), use_container_width=True, hide_index=True)
                st.metric("Rata-rata kadar analit", f"{rata_kadar:.5f}%")
                st.session_state.data_analit.append({
                    "Waktu": datetime.now().strftime("%d-%m-%Y %H:%M"),
                    "Nama analisis": nama_analisis,
                    "Metode": metode,
                    "Bentuk kadar": bentuk,
                    label_contoh: jumlah_sampel,
                    "Volume titrasi ulangan 1 (mL)": vol_analit1 if vol_analit1 > 0 else None,
                    "Volume titrasi ulangan 2 (mL)": vol_analit2 if vol_analit2 > 0 else None,
                    "Kadar ulangan 1 (%)": kadar_per_ulangan[1],
                    "Kadar ulangan 2 (%)": kadar_per_ulangan[2],
                    "Rata-rata kadar (%)": rata_kadar,
                })
                st.caption("Hasil telah dimasukkan ke bagian Data hasil perhitungan selama sesi aplikasi ini.")
            except ValueError as error:
                st.error(str(error))

# =========================================================
# TAB DATA HASIL PERHITUNGAN
# =========================================================
with tab_data:
    st.subheader("Data hasil perhitungan")
    st.markdown("### A. Tabel hasil standardisasi")
    if st.session_state.data_standardisasi:
        df_std = pd.DataFrame(st.session_state.data_standardisasi)
        st.dataframe(df_std, use_container_width=True, hide_index=True)
        csv_std = df_std.to_csv(index=False).encode("utf-8-sig")
        st.download_button("Unduh data standardisasi (CSV)", csv_std, "data_standardisasi_titracalc.csv", "text/csv")
    else:
        st.info("Belum ada data standardisasi yang dihitung.")

    st.divider()
    st.markdown("### B. Tabel hasil perhitungan analit")
    if st.session_state.data_analit:
        df_analit = pd.DataFrame(st.session_state.data_analit)
        st.dataframe(df_analit, use_container_width=True, hide_index=True)
        csv_analit = df_analit.to_csv(index=False).encode("utf-8-sig")
        st.download_button("Unduh data analit (CSV)", csv_analit, "data_analit_titracalc.csv", "text/csv")
    else:
        st.info("Belum ada data perhitungan analit.")

    if st.session_state.data_standardisasi or st.session_state.data_analit:
        st.divider()
        if st.button("Hapus seluruh data hasil perhitungan"):
            st.session_state.data_standardisasi = []
            st.session_state.data_analit = []
            st.session_state.hasil_standardisasi_aktif = None
            st.rerun()

# =========================================================
# TAB RUMUS DAN PETUNJUK
# =========================================================
with tab_rumus:
    st.subheader("Rumus perhitungan")
    st.markdown("""
    **Standardisasi titran**

    `N titran = massa standar (mg) / (fp standar × BE standar × volume titrasi (mL))`

    `M titran = N titran / faktor ekivalen titran`

    **Penetapan kadar % b/b**

    `Kadar (%) = [(V titrasi − V blanko) × N × BE analit × fp] / bobot contoh (mg) × 100`

    **Penetapan kadar % b/v**

    `Kadar (%) = [(V titrasi − V blanko) × N × BE analit × fp] / [volume contoh (mL) × 1000] × 100`

    **Rata-rata**

    `Rata-rata = jumlah hasil ulangan yang terisi / jumlah ulangan yang terisi`
    """)
    st.info("Jika hanya satu ulangan diisi, rata-rata sama dengan hasil ulangan tersebut. Jika dua ulangan diisi, rata-rata dibagi dua. Kolom ulangan kosong tidak dimasukkan dalam perhitungan.")
    st.markdown("### Penyesuaian berdasarkan jenis titrasi")
    st.markdown("""
    Rumus berbasis ekivalen dapat digunakan pada berbagai metode titrasi, tetapi **BE analit dan faktor ekivalen titran harus mengikuti reaksi yang benar**. Contoh faktor ekivalen umum:
    - Asam-basa: berdasarkan jumlah H⁺ atau OH⁻ yang bereaksi.
    - Permanganometri: KMnO₄ = 5 dalam suasana asam, 3 dalam suasana netral, dan 1 dalam suasana basa kuat.
    - Iodometri: Na₂S₂O₃ umumnya = 1; reaksi iodin dengan tiosulfat mengikuti stoikiometri 1:1.
    - Kompleksometri: EDTA umumnya bereaksi 1:1 dengan ion logam.
    - Argentometri: AgNO₃ umumnya = 1 untuk reaksi pengendapan ion monovalen seperti Cl⁻.

    Nilai tersebut merupakan panduan umum. Verifikasi berdasarkan persamaan reaksi dan prosedur praktikum yang digunakan.
    """)
    st.markdown("### Logika pemrograman yang digunakan")
    st.markdown("""
    - **Tipe data:** angka (`float`/`int`), teks (`str`), dan kondisi (`bool`).
    - **Percabangan `if/elif/else`:** memilih rumus kadar berdasarkan % b/b atau % b/v.
    - **Perulangan `for`:** menghitung konsentrasi dan kadar setiap ulangan yang diisi.
    - **Senarai/list:** menampung data ulangan.
    - **Tupel/tuple:** menyimpan nama indikator dan rentang penggunaannya.
    - **Kamus/dictionary:** menyimpan panduan metode serta hasil perhitungan.
    - **Fungsi:** memisahkan perhitungan normalitas, kadar, dan rata-rata.
    """)

st.divider()
st.caption("TitraCalc • Aplikasi pembelajaran analisis titrimetri. Cocokkan BE dan faktor ekivalen dengan reaksi serta SOP laboratorium.")
