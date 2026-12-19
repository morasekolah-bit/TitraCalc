# TitraCalc

Aplikasi pembelajaran analisis titrimetri berbasis Streamlit.

## Fitur
- Metode asam-basa, permanganometri, iodometri, kompleksometri, dan argentometri.
- Pada tab **Data hasil perhitungan**, tabel standardisasi menampilkan pengulangan, bobot standar, volume titrasi, normalitas, serta rata-rata normalitas.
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
\n\n**Tampilan data standardisasi:** seluruh hasil standardisasi ditampilkan dalam satu tabel gabungan. Setiap ulangan berada pada barisnya sendiri (Pengulangan 1, Pengulangan 2, dan Pengulangan 3), diikuti baris rata-rata, SD, dan %RSD. Jika dilakukan lebih dari satu proses standardisasi, kolom Standardisasi membedakan setiap proses.\n\n\n**Format tabel hasil:** setiap hasil standardisasi dan analit ditampilkan dalam satu tabel tetap berisi baris Pengulangan 1, 2, dan 3. Baris ulangan yang tidak dipilih (misalnya Pengulangan 2 dan 3 pada simplo) dibiarkan kosong. Baris rata-rata digabung pada bagian bawah tabel. SD dan %RSD ditampilkan tepat di bawah tabel.\n

**Rangkuman standardisasi:** seluruh data pengulangan standardisasi yang tersimpan digabungkan ke dalam satu tabel rangkuman. Tidak ada subjudul atau tabel terpisah seperti Standardisasi 1 dan Standardisasi 2. Nilai rata-rata normalitas, SD, dan %RSD dihitung dari seluruh hasil ulangan yang tergabung.
