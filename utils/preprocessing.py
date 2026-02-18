import re
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from config import STOPWORDS_UNFILTERED, STOPWORDS_FILTERED, SLANG_DICT


def casefolding(text):
    return str(text).lower()


def noise_removal(text):
    text = re.sub(r"&\w+;", " ", text)

    text = re.sub(r'http\S+|www\S+', ' ', text)

    text = re.sub(r"[^a-z\s]", " ", text)

    text = re.sub(r"\s+", " ", text).strip()
    return text


def slang_conversion(text, slang_dict=None):
    if slang_dict is None:
        slang_dict = SLANG_DICT
    
    tokens = text.split()
    tokens = [slang_dict.get(token, token) for token in tokens]
    return " ".join(tokens)


def stopwords_removal(text, stopwords=None):
    if stopwords is None:
        stopwords = STOPWORDS_UNFILTERED
    
    tokens = text.split()
    tokens = [token for token in tokens if token not in stopwords]
    return " ".join(tokens)


def stemming(text):
    factory = StemmerFactory()
    stemmer = factory.create_stemmer()
    return stemmer.stem(text)


def preprocess_text(text, task='aspect', slang_dict=None, apply_stemming=True):
    try:
        if task == 'sentiment':
            stopwords = STOPWORDS_FILTERED
        else:
            stopwords = STOPWORDS_UNFILTERED
        
        text = casefolding(text)

        text = noise_removal(text)

        text = slang_conversion(text, slang_dict)

        text = stopwords_removal(text, stopwords)

        if apply_stemming:
            text = stemming(text)

        text = stopwords_removal(text, stopwords)
        
        return text
    except Exception as e:
        print(f"Error in preprocessing: {e}")
        return ""
