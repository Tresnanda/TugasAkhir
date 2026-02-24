# ABSA Streamlit App

Aplikasi web untuk Aspect-Based Sentiment Analysis (ABSA) review smartphone berbahasa Indonesia.

## Fitur

- **3 Mode Input:**
  - 📝 Kalimat: Analisis single review
  - 🔗 Link: Scraping otomatis dari Tokopedia
  - 📊 CSV: Upload dan analisis batch review

- **Analisis:**
  - Ekstraksi aspek produk (7 kategori)
  - Klasifikasi sentimen (Positif/Negatif)
  - Confidence scores
  - Visualisasi interaktif

## Instalasi

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Pastikan file model tersedia:
- `cnn_absa_direct_vectors_filters_300 (2).keras`
- `cnn_sent_direct_vectors_filters_100.keras`  
- `custom_fasttext_model.bin` [Download dari Google Drive](https://drive.google.com/file/d/1zCt2CJ1B8GZp3bqQQpiaYYJbeX8wTG86/view?usp=sharing)
- `label_encoder_absa_vector.pkl`

## Menjalankan Aplikasi

```bash
streamlit run app.py
```

## Struktur Direktori

```
App/
├── app.py                          # Main application
├── config.py                       # Configuration
├── requirements.txt               # Dependencies
├── .streamlit/
│   └── config.toml               # Theme config
├── utils/
│   ├── __init__.py
│   ├── preprocessing.py          # Text preprocessing
│   ├── model_loader.py           # Model loading
│   ├── prediction.py             # Prediction logic
│   └── scraper.py                # Tokopedia scraper
└── [Model files]
```

## Format CSV

File CSV harus memiliki kolom:
- `Review Message` (required)
- `Product Rating` (optional)

## Kategori Aspek

1. Kondisi Fungsional Produk
2. Kondisi Kemasan dan Penampilan Produk Saat Diterima
3. Kesesuaian Spesifikasi dan Keaslian Produk
4. Kesesuaian Janji Pengiriman
5. Kualitas dan Responsivitas CS
6. Kelengkapan Bonus Sesuai Iklan
7. Status Keadaan Produk saat Diterima
