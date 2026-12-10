# Simulasi Hukum Archimedes — Eksperimen Telur Melayang

Simulasi interaktif Hukum Archimedes dan gaya apung dengan Python (Tkinter).

Program ini mensimulasikan telur (massa 60 g, volume 57,7268 cm³) yang dicelupkan ke dalam 3 gelas berisi larutan garam dengan kadar berbeda. Animasi menunjukkan posisi telur — tenggelam, melayang, atau terapung — beserta gaya berat (W), gaya apung (Fa), dan gaya normal (N).

## Fitur

- Animasi 3 gelas (A, B, C) dengan kadar garam yang bisa diubah
- Tabel perhitungan teoritis: tinggi air, massa jenis larutan, gaya apung, resultan, persentase tercelup
- Grafik perbandingan gaya apung penuh vs gaya berat
- Jendela "Perhitungan lengkap" dengan langkah rumus tiap gelas
- Tombol Terapkan, Ulangi animasi, Reset, dan Perhitungan lengkap

## Cara menjalankan

Butuh Python 3 dengan Tkinter (biasanya sudah termasuk di instalasi Python standar).

```bash
python simulasi_archimedes_final_animasi.py
```

Di Windows, klik dua kali file `.py` atau jalankan dari Command Prompt / PowerShell dengan perintah di atas.

## Parameter bawaan

| Parameter | Nilai |
|---|---|
| Jari-jari dalam gelas | 3,5 cm |
| Tinggi awal air | 8 cm |
| Garam gelas A | 0 sdt |
| Garam gelas B | 2,5 sdt |
| Garam gelas C | 6 sdt |
| Massa telur | 60 g |
| Volume telur | 57,7268 cm³ |
| Percepatan gravitasi | 10 m/s² |
| 1 sendok teh garam | 5 g |

Kondisi "Hampir melayang" dipakai saat resultan gaya berada dalam toleransi ±0,003 N.

## Catatan

Animasi bersifat skematis untuk keperluan pembelajaran, bukan pengukuran laboratorium.
