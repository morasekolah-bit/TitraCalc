import streamlit as st
import html
import pandas as pd
from datetime import datetime
from statistics import stdev

st.set_page_config(page_title="TitraCalc", page_icon="🧪", layout="wide")

st.markdown("""
<style>
    /* Warna: sidebar Pantone 19-4052 TCX (Classic Blue), area utama Pantone 13-4302 TCX (Skywriting). */

    /* ===== Area utama: latar Skywriting, teks hitam ===== */
    .stApp, [data-testid="stHeader"] { background-color: #C5D1DD; color: #000000; }
    [data-testid="stHeader"] * { color: #000000; }
    [data-testid="stMain"] :is(h1, h2, h3, p, label, li, span, strong, th, td),
    [data-testid="stMain"] [data-testid="stMetricValue"],
    [data-testid="stMain"] [data-testid="stMetricValue"] div,
    [data-testid="stMain"] [data-testid="stCaptionContainer"] {
        color: #000000 !important;
        opacity: 1 !important;
    }
    [data-testid="stTabs"] button[aria-selected="true"],
    [data-testid="stTabs"] [data-baseweb="tab-highlight"] { border-bottom-color: #0F4C81 !important; }
    [data-testid="stTabs"] [data-baseweb="tab-highlight"] { background-color: #0F4C81 !important; }

    /* Kotak isian dan tombol di area utama: putih dengan teks hitam. */
    [data-testid="stMain"] [data-baseweb="input"],
    [data-testid="stMain"] [data-baseweb="base-input"],
    [data-testid="stMain"] [data-baseweb="select"] > div,
    [data-testid="stMain"] input,
    [data-testid="stMain"] [data-testid="stNumberInput"] button,
    [data-testid="stMain"] button[kind^="secondary"],
    [data-testid="stMain"] button[kind="primary"] {
        background-color: #FFFFFF !important;
        color: #000000 !important;
    }
    [data-testid="stMain"] button[kind="primary"],
    [data-testid="stMain"] button[kind^="secondary"] { border: 1.5px solid #0F4C81 !important; }
    [data-baseweb="popover"] ul, [data-baseweb="popover"] li { background-color: #FFFFFF !important; color: #000000 !important; }

    /* ===== Sidebar: latar Classic Blue, teks putih ===== */
    [data-testid="stSidebar"] { background-color: #0F4C81; }
    [data-testid="stSidebar"] * { color: #FFFFFF !important; }
    [data-testid="stSidebar"] [data-baseweb="select"] > div,
    [data-testid="stSidebar"] [data-testid="stExpander"] details,
    [data-testid="stSidebar"] [data-testid="stExpander"] summary {
        background-color: #0F4C81 !important;
    }
    [data-testid="stSidebar"] [data-baseweb="select"] > div { border: 1px solid #FFFFFF; }
    [data-testid="stSidebar"] [data-baseweb="select"] svg { fill: #FFFFFF; }

    /* Rumus sedikit diperkecil dan diberi ruang gulir bila layar sempit. */
    [data-testid="stSidebar"] [data-testid="stLatex"],
    [data-testid="stSidebar"] .katex-display {
        font-size: 0.84em !important;
        max-width: 100%;
        overflow-x: auto;
        overflow-y: hidden;
        padding-bottom: 3px;
    }
    [data-testid="stSidebar"] .katex {
        font-size: 0.92em !important;
    }

    .recommendation-card {
        border: 1px solid #FFFFFF;
        border-radius: 9px; padding: 12px 14px; margin: 8px 0;
    }
    .recommendation-card ul { margin-bottom: 0; padding-left: 20px; }
    /* Streamlit versi baru: dropdown dan garis tab. */
    [data-testid="stSidebar"] .react-aria-ComboBox [role="group"],
    [data-testid="stSidebar"] .react-aria-ComboBox input,
    [data-testid="stSidebar"] .react-aria-ComboBox button { background-color: #0F4C81 !important; }
    [data-testid="stSidebar"] .react-aria-ComboBox [role="group"] { border-color: #FFFFFF !important; }
    [data-testid="stMain"] .react-aria-ComboBox [role="group"],
    [data-testid="stMain"] .react-aria-ComboBox input,
    [data-testid="stMain"] .react-aria-ComboBox button { background-color: #FFFFFF !important; color: #000000 !important; }
    [role="listbox"], [role="listbox"] * { background-color: #FFFFFF !important; color: #000000 !important; }
    .react-aria-SelectionIndicator { background-color: #0F4C81 !important; }
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] { opacity: 1 !important; }
</style>
""", unsafe_allow_html=True)

METODE = ["Asam-basa", "Permanganometri", "Iodometri", "Kompleksometri", "Argentometri"]
PENGULANGAN = {"Simplo (1)": 1, "Duplo (2)": 2, "Triplo (3)": 3}

PANDUAN_METODE = {
    "Asam-basa": {
        "titran": "Asam atau basa standar (misalnya HCl atau NaOH)",
        "faktor": "Faktor ekivalen mengikuti jumlah H+ atau OH- yang bereaksi.",
        "contoh": "HCl = 1; H2SO4 = 2; NaOH = 1; Ba(OH)2 = 2.",
        "indikator": [("Fenolftalein (PP)", "8,2–10,0"), ("Metil jingga", "3,1–4,4"), ("Bromtimol biru (BTB)", "6,0–7,6")],
    },
    "Permanganometri": {
        "titran": "Kalium permanganat (KMnO₄)",
        "faktor": "Faktor ekivalen KMnO₄ bergantung pada suasana reaksi.",
        "contoh": "Asam = 5; netral = 3; basa kuat = 1. Sesuaikan dengan reaksi.",
        "indikator": [("KMnO₄ sebagai indikator sendiri", "Titik akhir merah muda pucat permanen")],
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
        "contoh": "EDTA umumnya memiliki faktor ekivalen 1.",
        "indikator": [("Eriochrome Black T (EBT)", "Sekitar pH 10"), ("Mureksida", "Sekitar pH 12")],
    },
    "Argentometri": {
        "titran": "Perak nitrat (AgNO₃)",
        "faktor": "Faktor ekivalen ditentukan dari muatan ion dan stoikiometri pengendapan.",
        "contoh": "AgNO₃ umumnya memiliki faktor ekivalen 1.",
        "indikator": [("Kalium kromat (metode Mohr)", "Sekitar pH 6,5–10"), ("Indikator adsorpsi (metode Fajans)", "Bergantung sistem"), ("Besi(III) (metode Volhard)", "Suasana asam")],
    },
}

def hitung_rata_rata(data):
    return sum(data) / len(data) if data else None

def hitung_statistik(data):
    """SD sampel (n-1) dan %RSD; tidak dihitung untuk satu ulangan."""
    rata = hitung_rata_rata(data)
    if len(data) < 2:
        return rata, None, None
    sd = stdev(data)
    rsd = (sd / abs(rata) * 100) if rata != 0 else None
    return rata, sd, rsd

def hitung_normalitas(massa, fp, be, volume):
    return massa / (fp * be * volume)

def hitung_kadar(volume, blanko, normalitas, be, fp, jumlah_sampel, bentuk):
    volume_koreksi = volume - blanko
    if volume_koreksi < 0:
        raise ValueError("Volume titrasi tidak boleh lebih kecil daripada volume blanko.")
    pembilang = volume_koreksi * normalitas * be * fp
    if bentuk == "% b/b":
        return pembilang / jumlah_sampel * 100
    return pembilang / (jumlah_sampel * 1000) * 100

def fmt(x, digit=5):
    return "-" if x is None else f"{x:.{digit}f}"

if "data_standardisasi" not in st.session_state:
    st.session_state.data_standardisasi = []
if "data_analit" not in st.session_state:
    st.session_state.data_analit = []
if "hasil_standardisasi_aktif" not in st.session_state:
    st.session_state.hasil_standardisasi_aktif = None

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
    rekomendasi_html = "".join(
        f"<li><strong>{html.escape(nama)}</strong> — {html.escape(rentang)}</li>"
        for nama, rentang in info["indikator"]
    )
    st.markdown(
        f'<div class="recommendation-card"><ul>{rekomendasi_html}</ul></div>',
        unsafe_allow_html=True
    )
    st.caption("Pemilihan indikator dan faktor ekivalen harus disesuaikan dengan reaksi serta SOP praktikum.")

    st.divider()
    st.subheader("Panduan rumus perhitungan")
    st.caption("Rumus disusun berdasarkan perhitungan yang digunakan oleh kalkulator. Buka tiap bagian untuk melihat rumus dan keterangan variabel.")

    with st.expander("1. Standardisasi titran", expanded=True):
        st.markdown("Digunakan untuk menentukan konsentrasi titran melalui titrasi terhadap standar yang telah diketahui.")
        st.markdown("**Menghitung normalitas (N)**")
        st.latex(r"N = \frac{massa\ standar\ (mg)}{fp\ standar \times BE\ standar \times volume\ titrasi\ (mL)}")
        st.markdown("**Mengubah normalitas menjadi molaritas (M)**")
        st.latex(r"M = \frac{N}{faktor\ ekivalen\ titran}")
        st.markdown("""
        **Keterangan:**
        - Massa standar: bobot bahan standar yang ditimbang (mg).
        - fp standar: faktor pengenceran larutan standar.
        - BE standar: berat ekivalen standar (mg/ekivalen).
        - Volume titrasi: volume titran yang digunakan (mL).
        - Faktor ekivalen titran: jumlah ekivalen per mol sesuai reaksi.
        """)

    with st.expander("2. Penetapan kadar sampel"):
        st.markdown("Volume titrasi dikoreksi terlebih dahulu dengan mengurangi volume blanko.")
        st.markdown("**Volume titrasi terkoreksi**")
        st.latex(r"V_{koreksi} = V_t - V_b")
        st.markdown("**Kadar % b/b (berdasarkan bobot sampel)**")
        st.latex(r"Kadar\ (\%) = \frac{(V_t - V_b) \times N \times BE \times fp}{bobot\ contoh} \times 100")
        st.markdown("**Kadar % b/v (berdasarkan volume sampel)**")
        st.latex(r"Kadar\ (\%) = \frac{(V_t - V_b) \times N \times BE \times fp}{volume\ contoh \times 1000} \times 100")
        st.markdown("""
        **Keterangan:**
        - Vt: volume titrasi sampel (mL).
        - Vb: volume blanko (mL).
        - N: normalitas titran (N), dari standardisasi atau input manual.
        - BE analit: berat ekivalen analit (mg/ekivalen).
        - fp: faktor pengenceran analit.
        - Bobot contoh: massa sampel untuk pelaporan % b/b (mg).
        - Volume contoh: volume sampel untuk pelaporan % b/v (mL).
        - Angka 1000 pada rumus % b/v merupakan faktor konversi mL ke satuan volume yang digunakan dalam perhitungan.
        """)

    with st.expander("3. Pengolahan hasil pengulangan"):
        st.markdown("Statistik digunakan untuk merangkum hasil dari pengulangan simplo, duplo, atau triplo.")
        st.markdown("**Rata-rata**")
        st.latex(r"Rata-rata = \frac{\sum x_i}{n}")
        st.markdown("**Simpangan baku sampel (SD)**")
        st.latex(r"SD = \sqrt{\frac{\sum (x_i - \bar{x})^2}{n-1}}")
        st.markdown("**Persen simpangan baku relatif (%RSD)**")
        st.latex(r"\%RSD = \frac{SD}{\bar{x}} \times 100")
        st.markdown("""
        **Keterangan:**
        - xi: hasil pada pengulangan ke-i.
        - x̄: nilai rata-rata seluruh hasil.
        - n: jumlah pengulangan.
        - SD: ukuran sebaran hasil terhadap rata-rata.
        - %RSD: simpangan baku relatif dalam persen; semakin kecil nilainya, semakin rapat hasil pengulangan.
        """)
        st.info("SD menggunakan simpangan baku sampel (n−1). Pada simplo (1 ulangan), SD dan %RSD tidak dapat dihitung.")

    st.markdown("**Alur singkat penggunaan hasil:** standardisasi titran → gunakan normalitas hasil standardisasi pada penetapan kadar → hitung rata-rata, SD, dan %RSD sesuai jumlah pengulangan.")

tab_std, tab_kadar, tab_data = st.tabs([
    "Standardisasi titran", "Penetapan kadar", "Data hasil perhitungan"
])

with tab_std:
    st.subheader(f"Standardisasi titran — {metode}")
    pilihan_std = st.selectbox("Jumlah pengulangan standardisasi", list(PENGULANGAN), key="std_repeat")
    n_ulangan_std = PENGULANGAN[pilihan_std]
    st.caption(f"Mode {pilihan_std}: isi seluruh {n_ulangan_std} ulangan yang ditampilkan.")
    fp_standar = st.number_input("Faktor pengenceran standar", min_value=0.0001, value=1.0, step=0.1, key="std_fp")
    be_standar = st.number_input("BE standar (mg/ekivalen)", min_value=0.0001, value=53.0, step=0.1, key="std_be")
    faktor_ekivalen = st.number_input(
        "Faktor ekivalen titran untuk konversi N ke M",
        min_value=1, max_value=10, value=1, step=1, key="std_nfactor",
        help="Contoh: KMnO₄ suasana asam = 5; Na₂S₂O₃ = 1; EDTA = 1; AgNO₃ = 1. Sesuaikan dengan reaksi."
    )
    nama_titran = st.text_input("Nama titran", value=info["titran"], key="std_nama_titran")
    pasangan_std = []
    for i in range(n_ulangan_std):
        st.markdown(f"**Pengulangan {i+1}**")
        kolom_massa, kolom_volume = st.columns(2)
        massa = kolom_massa.number_input(f"Bobot standar {i+1} (mg)", min_value=0.0001, value=100.0, step=1.0, key=f"std_massa_{i+1}")
        volume = kolom_volume.number_input(f"Volume titrasi {i+1} (mL)", min_value=0.0001, value=20.0, step=0.1, key=f"std_volume_{i+1}")
        pasangan_std.append((massa, volume))

    if st.button("Hitung standardisasi", type="primary"):
        hasil_ulangan = [hitung_normalitas(m, fp_standar, be_standar, v) for m, v in pasangan_std]
        rata, sd, rsd = hitung_statistik(hasil_ulangan)
        baris = [{"Pengulangan": f"Pengulangan {i+1}", "Bobot standar (mg)": pasangan_std[i][0],
                  "Volume titrasi (mL)": pasangan_std[i][1], "Normalitas (N)": hasil_ulangan[i]}
                 for i in range(n_ulangan_std)]
        baris.append({"Pengulangan": "Rata-rata normalitas", "Bobot standar (mg)": "-",
                      "Volume titrasi (mL)": "-", "Normalitas (N)": rata})
        st.success("Standardisasi berhasil dihitung.")
        c1, c2, c3 = st.columns(3)
        c1.metric("Normalitas rata-rata", f"{rata:.6f} N")
        c2.metric("SD normalitas", fmt(sd, 6) + (" N" if sd is not None else ""))
        c3.metric("%RSD normalitas", fmt(rsd, 4) + ("%" if rsd is not None else ""))
        molaritas = rata / faktor_ekivalen
        st.metric("Molaritas rata-rata", f"{molaritas:.6f} M")
        if n_ulangan_std == 1:
            st.info("SD dan %RSD tidak dapat dihitung pada simplo karena hanya ada satu hasil.")
        st.session_state.hasil_standardisasi_aktif = {
            "metode": metode, "titran": nama_titran, "normalitas": rata,
            "molaritas": molaritas, "faktor_ekivalen": faktor_ekivalen
        }
        record = {
            "Waktu": datetime.now().strftime("%d-%m-%Y %H:%M"), "Metode": metode,
            "Nama titran": nama_titran, "Pengulangan": pilihan_std,
        }
        for i, (m, v) in enumerate(pasangan_std, start=1):
            record[f"Bobot standar ulangan {i} (mg)"] = m
            record[f"Volume titrasi ulangan {i} (mL)"] = v
            record[f"Konsentrasi ulangan {i} (N)"] = hasil_ulangan[i-1]
        record.update({"Normalitas rata-rata (N)": rata, "SD (N)": sd, "%RSD normalitas": rsd,
                       "Molaritas rata-rata (M)": molaritas})
        record["detail_tabel"] = baris + [{"Pengulangan": "SD", "Bobot standar (mg)": "-", "Volume titrasi (mL)": "-", "Normalitas (N)": sd},
                                             {"Pengulangan": "%RSD", "Bobot standar (mg)": "-", "Volume titrasi (mL)": "-", "Normalitas (N)": rsd}]
        st.session_state.data_standardisasi.append(record)

    if st.session_state.hasil_standardisasi_aktif:
        aktif = st.session_state.hasil_standardisasi_aktif
        st.info(f"Standardisasi aktif: {aktif['titran']} = {aktif['normalitas']:.6f} N atau {aktif['molaritas']:.6f} M.")

with tab_kadar:
    st.subheader(f"Penetapan kadar analit — {metode}")
    pilihan_analit = st.selectbox("Jumlah pengulangan penetapan kadar", list(PENGULANGAN), key="analit_repeat")
    n_ulangan_analit = PENGULANGAN[pilihan_analit]
    st.caption(f"Mode {pilihan_analit}: isi seluruh {n_ulangan_analit} ulangan yang ditampilkan.")
    sumber = st.radio("Sumber normalitas titran", ["Gunakan hasil standardisasi terakhir", "Masukkan normalitas manual"], horizontal=True)
    if sumber == "Gunakan hasil standardisasi terakhir":
        hasil_std = st.session_state.hasil_standardisasi_aktif
        if hasil_std:
            normalitas = st.number_input("Normalitas titran (N)", min_value=0.000001, value=float(hasil_std["normalitas"]), format="%.6f", key="kadar_n_std")
        else:
            st.warning("Belum ada hasil standardisasi. Masukkan normalitas secara manual atau hitung standardisasi terlebih dahulu.")
            normalitas = st.number_input("Normalitas titran (N)", min_value=0.000001, value=0.1, format="%.6f", key="kadar_n_fallback")
    else:
        normalitas = st.number_input("Normalitas titran (N)", min_value=0.000001, value=0.1, format="%.6f", key="kadar_n_manual")

    bentuk = st.selectbox("Bentuk pelaporan kadar", ["% b/b", "% b/v"])
    a, b, c = st.columns(3)
    with a:
        blanko = st.number_input("Volume blanko (mL)", min_value=0.0, value=0.0, step=0.1, key="kadar_blanko")
    with b:
        fp_analit = st.number_input("Faktor pengenceran analit", min_value=0.0001, value=1.0, step=0.1, key="kadar_fp")
    with c:
        be_analit = st.number_input("BE analit (mg/ekivalen)", min_value=0.0001, value=50.0, step=0.1, key="kadar_be")
    if bentuk == "% b/b":
        label_contoh = "Bobot contoh (mg)"
        satuan_contoh = "mg"
        nilai_awal_contoh = 1000.0
        langkah_contoh = 10.0
    else:
        label_contoh = "Volume contoh (mL)"
        satuan_contoh = "mL"
        nilai_awal_contoh = 10.0
        langkah_contoh = 0.1

    pasangan_analit = []
    for i in range(n_ulangan_analit):
        st.markdown(f"**Pengulangan {i+1}**")
        kolom_contoh, kolom_volume = st.columns(2)
        contoh = kolom_contoh.number_input(f"{label_contoh} ulangan {i+1}", min_value=0.0001, value=nilai_awal_contoh, step=langkah_contoh, key=f"kadar_contoh_{i+1}")
        volume = kolom_volume.number_input(f"Volume titrasi ulangan {i+1} (mL)", min_value=0.0001, value=20.0, step=0.1, key=f"kadar_volume_{i+1}")
        pasangan_analit.append((contoh, volume))
    nama_analisis = st.text_input("Nama/kode analisis", value=f"{metode} - {datetime.now().strftime('%d/%m/%Y')}", key="kadar_nama")

    if st.button("Hitung kadar analit", type="primary"):
        try:
            hasil_kadar = [hitung_kadar(v, blanko, normalitas, be_analit, fp_analit, contoh, bentuk)
                           for contoh, v in pasangan_analit]
            rata, sd, rsd = hitung_statistik(hasil_kadar)
            baris = [{"Pengulangan": f"Pengulangan {i+1}", label_contoh: pasangan_analit[i][0],
                      "Volume titrasi (mL)": pasangan_analit[i][1], f"Konsentrasi ({bentuk})": hasil_kadar[i]}
                     for i in range(n_ulangan_analit)]
            baris.append({"Pengulangan": "Rata-rata konsentrasi", label_contoh: "-",
                          "Volume titrasi (mL)": "-", f"Konsentrasi ({bentuk})": rata})
            st.success("Perhitungan kadar selesai.")
            x, y, z = st.columns(3)
            x.metric("Rata-rata konsentrasi", f"{rata:.5f}%")
            y.metric("SD konsentrasi", fmt(sd, 6) + ("%" if sd is not None else ""))
            z.metric("%RSD konsentrasi", fmt(rsd, 4) + ("%" if rsd is not None else ""))
            if n_ulangan_analit == 1:
                st.info("SD dan %RSD tidak dapat dihitung pada simplo karena hanya ada satu hasil.")
            record = {
                "Waktu": datetime.now().strftime("%d-%m-%Y %H:%M"), "Nama analisis": nama_analisis,
                "Metode": metode, "Bentuk kadar": bentuk, "Pengulangan": pilihan_analit,
                "Volume blanko (mL)": blanko,
            }
            for i, (contoh, v) in enumerate(pasangan_analit, start=1):
                record[f"{label_contoh} ulangan {i}"] = contoh
                record[f"Volume titrasi ulangan {i} (mL)"] = v
                record[f"Konsentrasi ulangan {i} (%)"] = hasil_kadar[i-1]
            record.update({"Rata-rata konsentrasi (%)": rata, "SD konsentrasi": sd, "%RSD konsentrasi": rsd})
            record["detail_tabel"] = baris + [{"Pengulangan": "SD", label_contoh: "-", "Volume titrasi (mL)": "-", f"Konsentrasi ({bentuk})": sd},
                                                {"Pengulangan": "%RSD", label_contoh: "-", "Volume titrasi (mL)": "-", f"Konsentrasi ({bentuk})": rsd}]
            st.session_state.data_analit.append(record)
            st.caption("Hasil telah dimasukkan ke bagian Data hasil perhitungan selama sesi aplikasi ini.")
        except ValueError as error:
            st.error(str(error))

with tab_data:
    st.subheader("Data hasil perhitungan")
    st.markdown("### A. Tabel hasil standardisasi")
    if st.session_state.data_standardisasi:
        # Gabungkan seluruh pengulangan standardisasi ke dalam satu tabel rangkuman.
        semua_baris_std = []
        semua_normalitas = []
        for record in st.session_state.data_standardisasi:
            for i in range(1, 4):
                nilai_n = record.get(f"Konsentrasi ulangan {i} (N)")
                if nilai_n is not None:
                    semua_baris_std.append({
                        "Pengulangan": f"Pengulangan {i}",
                        "BOBOT": record.get(f"Bobot standar ulangan {i} (mg)", ""),
                        "Volume Titrasi": record.get(f"Volume titrasi ulangan {i} (mL)", ""),
                        "Normalitas": nilai_n,
                    })
                    semua_normalitas.append(float(nilai_n))

        rata_gabungan, sd_gabungan, rsd_gabungan = hitung_statistik(semua_normalitas)
        semua_baris_std.append({
            "Pengulangan": "Rata-rata Normalitas",
            "BOBOT": "",
            "Volume Titrasi": "",
            "Normalitas": rata_gabungan,
        })
        df_std = pd.DataFrame(semua_baris_std)
        st.dataframe(df_std, use_container_width=True, hide_index=True)
        st.caption(
            f"SD normalitas: {fmt(sd_gabungan, 6)} N  |  "
            f"%RSD normalitas: {fmt(rsd_gabungan, 4)}%"
        )
        st.download_button("Unduh data standardisasi (CSV)", df_std.to_csv(index=False).encode("utf-8-sig"),
                           "data_standardisasi_titracalc.csv", "text/csv")
    else:
        st.info("Belum ada data standardisasi yang dihitung.")
    st.divider()
    st.markdown("### B. Tabel hasil perhitungan analit")
    if st.session_state.data_analit:
        semua_analit = []
        for nomor, record in enumerate(st.session_state.data_analit, start=1):
            st.markdown(f"**Hasil analisis {nomor} — {record['Nama analisis']} | {record['Metode']} | {record['Waktu']}**")
            label_contoh = "Bobot contoh (mg)" if record["Bentuk kadar"] == "% b/b" else "Volume contoh (mL)"
            rows = []
            for i in range(1, 4):
                key_c = f"{label_contoh} ulangan {i}"
                key_v = f"Volume titrasi ulangan {i} (mL)"
                key_h = f"Konsentrasi ulangan {i} (%)"
                rows.append({
                    "Pengulangan": f"Pengulangan {i}",
                    "Contoh": fmt(record.get(key_c), 4) if record.get(key_c) is not None else "",
                    "Volume Titrasi": fmt(record.get(key_v), 4) if record.get(key_v) is not None else "",
                    "Konsentrasi": fmt(record.get(key_h), 6) if record.get(key_h) is not None else "",
                })
            html_rows = "".join(
                f"<tr><td>{r['Pengulangan']}</td><td>{r['Contoh']}</td><td>{r['Volume Titrasi']}</td><td>{r['Konsentrasi']}</td></tr>"
                for r in rows
            )
            html_table = f"""
            <style>
              .titracalc-table {{width:100%; border-collapse:collapse; margin:8px 0 14px 0;}}
              .titracalc-table th,.titracalc-table td {{border:1px solid #888; padding:10px 12px; text-align:center;}}
              .titracalc-table th {{font-weight:700;}}
              .titracalc-table td:first-child {{text-align:left;}}
              .titracalc-table .average {{font-weight:700; text-align:left;}}
            </style>
            <table class="titracalc-table">
              <thead><tr><th>Pengulangan</th><th>{html.escape(label_contoh)}</th><th>Volume Titrasi</th><th>Konsentrasi</th></tr></thead>
              <tbody>{html_rows}
                <tr><td class="average">Rata-rata Konsentrasi</td><td colspan="3">{fmt(record.get("Rata-rata konsentrasi (%)"), 6)}%</td></tr>
              </tbody>
            </table>
            """
            st.markdown(html_table, unsafe_allow_html=True)
            st.caption(f"SD konsentrasi: {fmt(record.get('SD konsentrasi'), 6)}%  |  %RSD: {fmt(record.get('%RSD konsentrasi'), 4)}%")
            ekspor = pd.DataFrame(rows + [{
                "Pengulangan": "Rata-rata Konsentrasi", "Contoh": "", "Volume Titrasi": "",
                "Konsentrasi": record.get("Rata-rata konsentrasi (%)")
            }])
            ekspor.insert(0, "Nama analisis", record["Nama analisis"])
            ekspor.insert(0, "Metode", record["Metode"])
            ekspor.insert(0, "Waktu", record["Waktu"])
            semua_analit.append(ekspor)
        df_analit = pd.concat(semua_analit, ignore_index=True)
        st.download_button("Unduh data analit (CSV)", df_analit.to_csv(index=False).encode("utf-8-sig"),
                           "data_analit_titracalc.csv", "text/csv")
    else:
        st.info("Belum ada data perhitungan analit.")
    if st.session_state.data_standardisasi or st.session_state.data_analit:
        st.divider()
        if st.button("Hapus seluruh data hasil perhitungan"):
            st.session_state.data_standardisasi = []
            st.session_state.data_analit = []
            st.session_state.hasil_standardisasi_aktif = None
            st.rerun()

st.divider()
st.caption("TitraCalc • Aplikasi pembelajaran analisis titrimetri. Cocokkan BE dan faktor ekivalen dengan reaksi serta SOP laboratorium.")
