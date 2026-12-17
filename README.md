# TitraCalc

TitraCalc adalah aplikasi web sederhana berbasis Python dan Streamlit untuk membantu perhitungan analisis titrimetri. Aplikasi dibuat dalam satu file utama, `app.py`, sehingga mudah dipublikasikan melalui GitHub dan Streamlit Community Cloud.

## Fitur
- Pilihan titrasi: asam-basa, permanganometri, kompleksometri, dan argentometri.
- Input volume titran atau sampel untuk duplo maupun triplo.
- Standardisasi titran: normalitas dan molaritas.
- Perhitungan kadar analit (% b/b dan % b/v), termasuk koreksi blanko dan faktor pengenceran.
- Rata-rata, standar deviasi sampel, %RSD, dan interpretasi presisi.
- Rekomendasi indikator beserta rentang pH umum.
- Riwayat hasil selama sesi aplikasi berjalan, grafik ulangan dan antaranalisis, serta unduh CSV.

## Struktur folder

```text
TitraCalc/
├── app.py
├── requirements.txt
└── README.md
```

## Cara menjalankan di komputer

1. Pastikan Python sudah terpasang.
2. Buka terminal pada folder TitraCalc.
3. Buat virtual environment (opsional tetapi disarankan):

   ```bash
   python -m venv venv
   ```

4. Aktifkan virtual environment:

   **Windows**
   ```bash
   venv\Scripts\activate
   ```

   **macOS/Linux**
   ```bash
   source venv/bin/activate
   ```

5. Instal pustaka:

   ```bash
   pip install -r requirements.txt
   ```

6. Jalankan aplikasi:

   ```bash
   streamlit run app.py
   ```

Aplikasi akan terbuka melalui alamat lokal yang ditampilkan Streamlit, biasanya `http://localhost:8501`.

## Cara publikasi melalui GitHub dan Streamlit Community Cloud

1. Buat repository baru di GitHub, misalnya `TitraCalc`.
2. Unggah `app.py`, `requirements.txt`, dan `README.md` ke repository.
3. Masuk ke [Streamlit Community Cloud](https://share.streamlit.io/).
4. Hubungkan akun GitHub jika belum terhubung.
5. Pilih **Create app**, lalu pilih repository, branch, dan file utama `app.py`.
6. Tekan **Deploy**. Streamlit akan memasang dependensi dari `requirements.txt`.

## Rumus yang digunakan

Keterangan umum:
- `BE` = berat ekuivalen.
- `Mr` = massa molekul relatif.
- `N` = normalitas titran.
- `M` = molaritas titran.
- `fp` = faktor pengenceran/penyiapan sesuai prosedur.
- `V` = volume titran atau volume terkoreksi (mL).
- `n` = jumlah ulangan.

### 1. Berat ekuivalen

```text
BE = Mr / valensi
```

### 2. Normalitas titran

```text
N titran = massa standar (mg) / (fp standar × BE × V titran (mL))
```

Aplikasi menghitung normalitas untuk setiap ulangan, kemudian menampilkan rata-ratanya.

### 3. Molaritas titran

```text
M titran = N titran / valensi titran
```

### 4. Kadar analit (% b/b)

```text
Kadar = ((V sampel − V blanko) × N × BE × fp) / massa sampel (mg) × 100
```

### 5. Kadar analit (% b/v)

```text
Kadar = ((V sampel − V blanko) × N × BE × fp) / (volume sampel (mL) × 1000) × 100
```

### 6. Rata-rata

```text
Rata-rata = jumlah seluruh data / n
```

### 7. Standar deviasi sampel

```text
SD = akar[Σ(x − rata-rata)² / (n − 1)]
```

### 8. Persen RSD

```text
%RSD = (SD / |rata-rata|) × 100
```

## Ringkasan logika pemrograman

Aplikasi menerapkan konsep dasar pemrograman berikut:

- **Tipe data:** `float` dan `int` untuk angka, `str` untuk teks, serta `bool` untuk kondisi.
- **Percabangan:** `if`, `elif`, dan `else` untuk memilih jenis perhitungan kadar dan interpretasi presisi.
- **Perulangan:** `for` untuk memproses setiap data ulangan.
- **Senarai/list:** menyimpan data volume titrasi dan hasil perhitungan.
- **Tupel/tuple:** menyimpan informasi indikator dalam bentuk pasangan data.
- **Kamus/dictionary:** menyimpan rekomendasi indikator dan data hasil.
- **Fungsi:** mengelompokkan perhitungan rata-rata, SD, %RSD, interpretasi, dan format angka.

## Catatan penggunaan dan batasan

1. Hasil perhitungan mengikuti rumus yang dicantumkan dalam spesifikasi tugas. Pastikan satuan massa, BE, volume, valensi, dan faktor pengenceran konsisten dengan metode praktikum.
2. Nilai BE analit dan BE standar harus ditentukan berdasarkan reaksi stoikiometri yang digunakan; jangan otomatis menganggap BE selalu sama dengan Mr.
3. Interpretasi %RSD di aplikasi adalah pedoman praktis umum, bukan batas penerimaan universal. Gunakan kriteria pada modul, metode tervalidasi, atau SOP laboratorium.
4. Rekomendasi indikator bersifat umum. Pemilihan akhir harus mempertimbangkan reaksi, pH, matriks sampel, dan prosedur metode.
5. Riwayat disimpan di `st.session_state`, sehingga hanya bertahan selama sesi aplikasi aktif dan tidak menjadi basis data permanen.

## Pengembangan berikutnya

Aplikasi dapat dikembangkan dengan fitur penyimpanan permanen, ekspor laporan PDF, pemilihan reaksi spesifik, serta validasi stoikiometri untuk masing-masing metode titrasi.
