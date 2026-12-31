import re
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize

for pkg in ("punkt", "punkt_tab", "stopwords", "wordnet", "omw-1.4"):
    nltk.download(pkg, quiet=True)

STOP_WORDS = set(stopwords.words("english"))
LEMMATIZER = WordNetLemmatizer()

# Hinglish / short-form -> standard English keywords
SYNONYMS = {
    "paise": "refund",
    "wapas": "return",
    "paisa": "refund",
    "bil": "invoice",
    "bill": "invoice",
    "cancle": "cancel",
    "delivry": "delivery",
    "deliveri": "delivery",
    "refnd": "refund",
    "pasword": "password",
    "pwd": "password",
    "cod": "cash on delivery",
    "otp": "verification code",
}


def preprocess_text(text: str) -> str:
    text = (text or "").lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    tokens = word_tokenize(text)

    normalized = [SYNONYMS.get(tok, tok) for tok in tokens]
    expanded_tokens = []
    for tok in normalized:
        expanded_tokens.extend(tok.split())

    cleaned = [
        LEMMATIZER.lemmatize(tok)
        for tok in expanded_tokens
        if tok not in STOP_WORDS and len(tok) > 1
    ]
    return " ".join(cleaned)