# TitraCalc (Versi Revisi)

TitraCalc adalah aplikasi web berbasis Python dan Streamlit untuk membantu perhitungan analisis titrimetri.

## Fitur
- Metode: asam-basa, permanganometri, iodometri, kompleksometri, dan argentometri.
- Standardisasi titran dengan satu atau dua ulangan opsional.
- Perhitungan normalitas dan molaritas titran.
- Penetapan kadar analit (% b/b atau % b/v), termasuk koreksi blanko dan faktor pengenceran.
- Satu atau dua ulangan; ulangan kosong tidak dihitung dalam rata-rata.
- Data hasil perhitungan berupa tabel standardisasi dan tabel analit.
- Unduh masing-masing tabel sebagai CSV.
- Rekomendasi indikator dan panduan faktor ekivalen berdasarkan metode.

## Isi repository
```text
TitraCalc/
├── app.py
├── requirements.txt
└── README.md
```

## Menjalankan secara lokal
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy melalui Streamlit Community Cloud
1. Unggah `app.py`, `requirements.txt`, dan `README.md` ke repository GitHub.
2. Buka https://share.streamlit.io/ dan login dengan GitHub.
3. Pilih **Create app**.
4. Pilih repository, branch `main`, dan main file path `app.py`.
5. Klik **Deploy**.

## Rumus yang digunakan

### Standardisasi
```text
N titran = massa standar (mg) / (fp standar × BE standar × volume titrasi (mL))
M titran = N titran / faktor ekivalen titran
```

### Kadar % b/b
```text
Kadar (%) = [(V titrasi − V blanko) × N × BE analit × fp] / bobot contoh (mg) × 100
```

### Kadar % b/v
```text
Kadar (%) = [(V titrasi − V blanko) × N × BE analit × fp] / [volume contoh (mL) × 1000] × 100
```

### Rata-rata
```text
Rata-rata = jumlah hasil ulangan yang terisi / jumlah ulangan yang terisi
```

## Faktor ekivalen menurut metode
- **Asam-basa:** ditentukan dari jumlah H+ atau OH- yang bereaksi.
- **Permanganometri:** KMnO4 umumnya memiliki faktor 5 dalam suasana asam, 3 dalam suasana netral, dan 1 dalam suasana basa kuat.
- **Iodometri:** Na2S2O3 umumnya memiliki faktor 1.
- **Kompleksometri:** EDTA umumnya bereaksi 1:1 dengan ion logam, sehingga faktor ekivalennya 1.
- **Argentometri:** AgNO3 umumnya memiliki faktor 1 untuk pengendapan ion monovalen seperti klorida.

**Penting:** Perhitungan normalitas berbasis ekivalen dapat dipakai pada seluruh metode di atas, tetapi BE standar, BE analit, dan faktor ekivalen titran wajib mengikuti reaksi stoikiometri serta kondisi praktikum. Angka faktor di atas adalah panduan umum, bukan pengganti verifikasi reaksi.

## Ringkasan konsep pemrograman
- Tipe data: `float`, `int`, `str`, dan `bool`.
- Percabangan: `if/elif/else` untuk pemilihan rumus.
- Perulangan: `for` untuk memproses ulangan.
- Senarai: `list` untuk menyimpan hasil ulangan.
- Tupel: `tuple` untuk menyimpan pasangan indikator dan rentang.
- Kamus: `dict` untuk menyimpan panduan metode dan data.
- Fungsi: untuk memisahkan proses hitung normalitas, kadar, dan rata-rata.

## Batasan
- Data hasil disimpan pada sesi Streamlit (`st.session_state`), belum tersimpan permanen di database.
- Interpretasi presisi SD/%RSD sengaja tidak ditampilkan sesuai revisi.
- Pengguna bertanggung jawab memastikan BE dan faktor ekivalen sesuai persamaan reaksi yang digunakan.
