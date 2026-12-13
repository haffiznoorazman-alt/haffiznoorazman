# Baju Tidur Kaftan (milk silk): 4 video affiliate TikTok, 20 saat setiap satu

## Output
| Fail | Gaya |
|---|---|
| `out/VIDEO_01_baju_tidur_20s.mp4` | **Clean Editorial**: teks putih/kuning minimal, potongan white-flash, slow push-in, pointer putih nipis, size chart dalam kad putih |
| `out/VIDEO_02_baju_tidur_20s.mp4` | **Pink Pop**: pembuka makro kain, transisi push/whip, blok label pink, kaunter "0 → 100 RIBU+", corner bracket, scene akhir terbahagi (produk atas, jadual pink bawah) |
| `out/VIDEO_03_baju_tidur_20s.mp4` | **Magazine Editorial**: palet krim & navy, tajuk serif, foto berbingkai, cross-fade, 4 callout kain, triptych corak, scene akhir split (produk kiri, kad saiz kanan) |
| `out/VIDEO_04_baju_tidur_20s.mp4` | **Dark Dynamic**: grade gelap + vignette, transisi zoom-punch, sarikata karaoke ikut perkataan, chip kaca, pointer kuning, 3 kad saiz kaca di atas produk |

Semua video: 1080×1920, 30 fps, H.264 + AAC, tepat 20.0 s.

## Voice-over master (SATU generation sahaja, diguna semula dalam keempat-empat video)
- ElevenLabs `eleven_v4`, suara **Aisyah – Social Media Narrator** (`tpzx5OBX8kbIrw1S4Pce`, Bahasa Melayu), 1 take, 320 kredit.
- Skrip (47 patah perkataan):
  > [excited] Baju tidur yang laku satu Malaysia! Dah lebih 100 ribu terjual! [enthusiastic] Kain milk silk lembut, ringan, tak panas... memang selesa nak tidur. Leher bulat luas, potongan longgar, corak pun comel-comel! [confident] Ada size S, M dan L, pilih ikut ukuran dada. [excited] Nak order, klik beg kuning sekarang!
- Audio mentah 22.2 s → dipendekkan dengan FFmpeg/numpy (jeda antara frasa dirapatkan kepada 70 ms + `atempo` 1.07, loudnorm −14 LUFS, true peak −1.5 dB) → **19.39 s**. Bermula pada 0.15 s, CTA habis pada 19.62 s, iaitu sebelum video tamat.
- Timestamp perkataan diambil daripada output ElevenLabs dan dipetakan semula selepas suntingan (`audio/words_final.json`). Semua teks, pointer dan highlight size chart disegerakkan dengan timestamp ini.

## Sumber fakta
- Material milk silk, leher bulat luas, one-piece dress: halaman produk.
- 109.7K terjual, rating 4.7 (15.7K ulasan): halaman produk. Suara menyebut "lebih 100 ribu".
- "Ringan", "tak panas", "lembut", "selesa": ulasan pembeli.
- **Size chart**: penjual TIDAK memberi panduan berat badan (KG). Jadi ikut keutamaan sistem, ukuran dada digunakan (S 44.8″/114 cm, M 49.6″/126 cm, L 59.8″/152 cm) bersama panjang (49.6″/50.8″/52.0″). Nilai ini ialah ukuran keliling, kerana 114 cm mustahil sebagai lebar rata untuk bahu 56 cm. Sebab itu label ditulis **LILIT DADA** dan bukan "lebar dada". Unit inci & cm dikekalkan seperti sumber, termasuk nota "beza 1–3 cm".
- Tiada harga, diskaun atau flash sale dipaparkan atau disebut.

## Bina semula
```
./render_all.sh        # render 4 trek video (pointer dijejak dengan optical flow OpenCV)
python3 mix.py 1 2 3 4 # SFX sintetik + VO master yang sama → MP4 akhir
```
Keperluan: ffmpeg, Python 3, numpy, Pillow, opencv-python-headless.
