import streamlit as st
import tensorflow as tf
import fasttext
import pickle
from config import (
    ASPECT_MODEL_PATH,
    SENTIMENT_MODEL_PATH,
    FASTTEXT_MODEL_PATH,
    LABEL_ENCODER_PATH
)


@st.cache_resource
def load_aspect_model():
    try:
        model = tf.keras.models.load_model(ASPECT_MODEL_PATH)
        return model
    except Exception as e:
        st.error(f"Error loading aspect model: {e}")
        return None


@st.cache_resource
def load_sentiment_model():
    try:
        model = tf.keras.models.load_model(SENTIMENT_MODEL_PATH)
        return model
    except Exception as e:
        st.error(f"Error loading sentiment model: {e}")
        return None


@st.cache_resource
def load_fasttext_model():
    try:
        model = fasttext.load_model(FASTTEXT_MODEL_PATH)
        return model
    except Exception as e:
        st.error(f"Error loading FastText model: {e}")
        return None


@st.cache_resource
def load_label_encoder():
    try:
        with open(LABEL_ENCODER_PATH, 'rb') as f:
            label_encoder = pickle.load(f)
        return label_encoder
    except Exception as e:
        st.error(f"Error loading label encoder: {e}")
        return None


def load_all_models():

    aspect_model = load_aspect_model()
    sentiment_model = load_sentiment_model()
    fasttext_model = load_fasttext_model()
    label_encoder = load_label_encoder()
    
    return aspect_model, sentiment_model, fasttext_model, label_encoder
