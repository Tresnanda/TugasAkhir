import json

ASPECT_MODEL_PATH = 'cnn_absa_direct_vectors_filters_300 (2).keras'
SENTIMENT_MODEL_PATH = 'cnn_sent_direct_vectors_filters_100.keras'
FASTTEXT_MODEL_PATH = 'custom_fasttext_model.bin'
LABEL_ENCODER_PATH = 'label_encoder_absa_vector.pkl'

SLANG_DICT_PATH = 'merged_slang_dict.json'
STOPWORDS_UNFILTERED_PATH = 'stopwords-id.txt'  # For aspect classification
STOPWORDS_FILTERED_PATH = 'stopwords-id-filtered.txt'  # For sentiment classification

MAX_SEQUENCE_LENGTH_ASPECT = 207
MAX_SEQUENCE_LENGTH_SENTIMENT = 207
FASTTEXT_DIM = 100

ASPECT_CATEGORIES = {
    0: "Kondisi Fungsional Produk",
    1: "Kondisi Kemasan dan Penampilan Produk Saat Diterima",
    2: "Kesesuaian Spesifikasi dan Keaslian Produk",
    3: "Kesesuaian Janji Pengiriman",
    4: "Kualitas dan Responsivitas CS",
    5: "Kelengkapan Bonus Sesuai Iklan",
    6: "Status Keadaan Produk saat Diterima"
}

SENTIMENT_LABELS = {
    0: "Negatif",
    1: "Positif"
}

APP_TITLE = "Aspek Based Sentiment Analysis Review Lapak Smartphone"
PRIMARY_COLOR = "#6B8E23"
BACKGROUND_COLOR = "#2B2B2B"
SECONDARY_BG_COLOR = "#3A3A3A"
TEXT_COLOR = "#E0E0E0"

def load_slang_dict():
    try:
        with open(SLANG_DICT_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading slang dictionary: {e}")
        return {}

def load_stopwords(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return [line.strip() for line in f if line.strip()]
    except Exception as e:
        print(f"Error loading stopwords from {filepath}: {e}")
        return []

STOPWORDS_UNFILTERED = load_stopwords(STOPWORDS_UNFILTERED_PATH)
STOPWORDS_FILTERED = load_stopwords(STOPWORDS_FILTERED_PATH)
SLANG_DICT = load_slang_dict()
