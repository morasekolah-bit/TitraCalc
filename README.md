# TitraCalc

Aplikasi pembelajaran analisis titrimetri berbasis Streamlit.

## Fitur
- Metode asam-basa, permanganometri, iodometri, kompleksometri, dan argentometri.
- Pada tab **Data hasil perhitungan**, tabel standardisasi memakai satu format: Pengulangan | BOBOT | Volume Titrasi | Normalitas, dengan baris rata-rata normalitas.
- Pada tab **Data hasil perhitungan**, tabel analit menampilkan pengulangan, bobot/volume contoh, volume titrasi, konsentrasi, serta rata-rata konsentrasi.
- Pilihan pengulangan simplo (1), duplo (2), dan triplo (3) untuk kedua jenis perhitungan.
- Perhitungan rata-rata, SD (simpangan baku sampel, n-1), dan %RSD untuk normalitas serta konsentrasi.
- Rekomendasi indikator berdasarkan metode.
- Riwayat hasil perhitungan dan unduhan CSV.

## Rumus
`N = massa standar (mg) / (fp standar × BE standar × volume titrasi (mL))`

`M = N / faktor ekivalen titran`

`% b/b = [(V titrasi − V blanko) × N × BE analit × fp] / bobot contoh (mg) × 100`

`% b/v = [(V titrasi − V blanko) × N × BE analit × fp] / [volume contoh (mL) × 1000] × 100`

`SD = sqrt(sum((xi - rata-rata)^2) / (n - 1))`

`%RSD = (SD / rata-rata) × 100`

Catatan: SD dan %RSD tidak dapat dihitung pada simplo karena hanya ada satu hasil. Aplikasi menampilkan tanda "-" untuk kedua nilai tersebut.

## Menjalankan aplikasi
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy ke Streamlit Community Cloud
1. Unggah `app.py`, `requirements.txt`, dan `README.md` ke repository GitHub.
2. Buka Streamlit Community Cloud dan pilih repository tersebut.
3. Gunakan branch `main` dan main file path `app.py`.
4. Klik Deploy. Perubahan pada GitHub akan memicu deployment ulang.


## Format tampilan
- Bagian **Standardisasi titran** dan **Penetapan kadar** tetap menggunakan tampilan input seperti versi sebelumnya, dengan pemilihan jumlah pengulangan simplo, duplo, atau triplo.
- Tabel berbentuk baris pengulangan hanya ditampilkan pada tab **Data hasil perhitungan**.
- **Standardisasi:** Pengulangan | Bobot standar | Volume titrasi | Normalitas. Baris akhir menampilkan rata-rata normalitas, SD, dan %RSD.
- **Penetapan analit:** Pengulangan | Bobot contoh (untuk % b/b) atau volume contoh (untuk % b/v) | Volume titrasi | Konsentrasi. Baris akhir menampilkan rata-rata konsentrasi, SD, dan %RSD.
\n\n**Tampilan data standardisasi:** setiap hasil standardisasi ditampilkan dalam satu tabel dengan empat kolom: Pengulangan, BOBOT, Volume Titrasi, dan Normalitas. Baris Pengulangan 1, 2, dan 3 selalu tersedia; pada simplo hanya baris 1 yang terisi, pada duplo baris 1 dan 2 yang terisi, dan pada triplo ketiganya terisi. Baris terakhir menampilkan rata-rata normalitas. SD dan %RSD tetap ditampilkan sebagai ringkasan di atas tabel, bukan sebagai baris tambahan.\n