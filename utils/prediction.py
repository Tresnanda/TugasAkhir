import numpy as np
from tensorflow.keras.preprocessing.text import text_to_word_sequence
from utils.preprocessing import preprocess_text
from config import (
    MAX_SEQUENCE_LENGTH_ASPECT,
    MAX_SEQUENCE_LENGTH_SENTIMENT,
    ASPECT_CATEGORIES,
    SENTIMENT_LABELS
)


def text_to_vector_sequence(text, max_len, ft_model):
    embedding_dim = ft_model.get_dimension()
    vector_matrix = np.zeros((1, max_len, embedding_dim), dtype='float32')
    
    words = text_to_word_sequence(str(text))
    
    for j, word in enumerate(words):
        if j >= max_len:
            break
        vector_matrix[0, j, :] = ft_model.get_word_vector(word)
    
    return vector_matrix


def predict_aspect(text, aspect_model, ft_model, label_encoder):

    preprocessed_text = preprocess_text(text, task='aspect')
    
    X = text_to_vector_sequence(preprocessed_text, MAX_SEQUENCE_LENGTH_ASPECT, ft_model)
    
    predictions = aspect_model.predict(X, verbose=0)
    predicted_class = np.argmax(predictions[0])
    confidence = predictions[0][predicted_class]
    
    aspect_name = label_encoder.inverse_transform([predicted_class])[0]
    
    all_probs = {
        label_encoder.inverse_transform([i])[0]: float(predictions[0][i])
        for i in range(len(predictions[0]))
    }
    
    return aspect_name, float(confidence), all_probs, preprocessed_text


def predict_sentiment(text, sentiment_model, ft_model):

    preprocessed_text = preprocess_text(text, task='sentiment')
    
    X = text_to_vector_sequence(preprocessed_text, MAX_SEQUENCE_LENGTH_SENTIMENT, ft_model)
    
    predictions = sentiment_model.predict(X, verbose=0)
    
    positive_prob = float(predictions[0][0])
    negative_prob = 1.0 - positive_prob
    
    if positive_prob > 0.5:
        predicted_class = 1
        confidence = positive_prob
    else:
        predicted_class = 0
        confidence = negative_prob
    
    sentiment_label = SENTIMENT_LABELS[predicted_class]
    
    probs = {
        SENTIMENT_LABELS[0]: negative_prob,
        SENTIMENT_LABELS[1]: positive_prob
    }
    
    return sentiment_label, confidence, probs, preprocessed_text


def predict_review(original_text, aspect_model, sentiment_model, 
                   ft_model, label_encoder):
    aspect, aspect_conf, aspect_probs, aspect_preprocessed = predict_aspect(
        original_text, aspect_model, ft_model, label_encoder
    )
    
    sentiment, sentiment_conf, sentiment_probs, sentiment_preprocessed = predict_sentiment(
        original_text, sentiment_model, ft_model
    )
    
    return {
        'original_text': original_text,
        'aspect_preprocessed': aspect_preprocessed,
        'sentiment_preprocessed': sentiment_preprocessed,
        'aspect': aspect,
        'aspect_confidence': aspect_conf,
        'aspect_probabilities': aspect_probs,
        'sentiment': sentiment,
        'sentiment_confidence': sentiment_conf,
        'sentiment_probabilities': sentiment_probs
    }
