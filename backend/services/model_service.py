"""
Unified model-loading + inference layer for all 3 classifiers plus an
ensemble. Models are loaded lazily and cached; missing model files degrade
gracefully (that model is reported as "unavailable" instead of crashing
the API), so you can run the app before every model has been trained.
"""
import os
import pickle
import numpy as np
import re

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, "models")

_cache = {}


def _load_tfidf_nb():
    if "tfidf_nb" in _cache:
        return _cache["tfidf_nb"]
    vec_path = os.path.join(MODELS_DIR, "spam_tfidf.pkl")
    clf_path = os.path.join(MODELS_DIR, "spam_nb.pkl")
    if not (os.path.exists(vec_path) and os.path.exists(clf_path)):
        _cache["tfidf_nb"] = None
        return None
    with open(vec_path, "rb") as f:
        vectorizer = pickle.load(f)
    with open(clf_path, "rb") as f:
        clf = pickle.load(f)
    _cache["tfidf_nb"] = (vectorizer, clf)
    return _cache["tfidf_nb"]


def _load_lstm():
    if "lstm" in _cache:
        return _cache["lstm"]
    model_path = os.path.join(MODELS_DIR, "spam_lstm.h5")
    tok_path = os.path.join(MODELS_DIR, "tokenizer.pkl")
    if not (os.path.exists(model_path) and os.path.exists(tok_path)):
        _cache["lstm"] = None
        return None
    from tensorflow.keras.models import load_model
    model = load_model(model_path)
    with open(tok_path, "rb") as f:
        tokenizer = pickle.load(f)
    _cache["lstm"] = (model, tokenizer)
    return _cache["lstm"]


def _load_bert():
    if "bert" in _cache:
        return _cache["bert"]
    bert_dir = os.path.join(MODELS_DIR, "spam_bert")
    if not os.path.isdir(bert_dir) or not os.listdir(bert_dir):
        _cache["bert"] = None
        return None
    import torch
    from transformers import DistilBertTokenizerFast, DistilBertForSequenceClassification
    tokenizer = DistilBertTokenizerFast.from_pretrained(bert_dir)
    model = DistilBertForSequenceClassification.from_pretrained(bert_dir)
    model.eval()
    _cache["bert"] = (model, tokenizer)
    return _cache["bert"]


def _clean(text):
    return re.sub(r"\s+", " ", text or "").strip()


def predict_tfidf_nb(text):
    loaded = _load_tfidf_nb()
    if loaded is None:
        return None
    vectorizer, clf = loaded
    X = vectorizer.transform([text])
    proba = clf.predict_proba(X)[0]
    spam_prob = float(proba[1])
    return {"label": "spam" if spam_prob >= 0.5 else "legitimate", "confidence": spam_prob}


def predict_lstm(text):
    loaded = _load_lstm()
    if loaded is None:
        return None
    model, tokenizer = loaded
    from tensorflow.keras.preprocessing.sequence import pad_sequences
    seq = tokenizer.texts_to_sequences([text])
    padded = pad_sequences(seq, maxlen=200, padding="post", truncating="post")
    spam_prob = float(model.predict(padded, verbose=0)[0][0])
    return {"label": "spam" if spam_prob >= 0.5 else "legitimate", "confidence": spam_prob}


def predict_bert(text):
    loaded = _load_bert()
    if loaded is None:
        return None
    import torch
    model, tokenizer = loaded
    inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=128)
    with torch.no_grad():
        logits = model(**inputs).logits
        probs = torch.softmax(logits, dim=1)[0]
    spam_prob = float(probs[1])
    return {"label": "spam" if spam_prob >= 0.5 else "legitimate", "confidence": spam_prob}


PREDICTORS = {
    "tfidf_nb": predict_tfidf_nb,
    "lstm": predict_lstm,
    "distilbert": predict_bert,
}


def classify(text, model_name=None):
    """
    model_name: one of 'tfidf_nb' | 'lstm' | 'distilbert' | 'ensemble' | None (=ensemble)
    Returns dict with label, confidence, model_used, and full model_comparison.
    """
    text = _clean(text)
    comparison = {}
    for name, fn in PREDICTORS.items():
        result = fn(text)
        comparison[name] = result if result is not None else {"label": None, "confidence": None, "unavailable": True}

    available = {k: v for k, v in comparison.items() if v.get("confidence") is not None}

    if model_name and model_name in PREDICTORS and comparison[model_name].get("confidence") is not None:
        chosen = comparison[model_name]
        model_used = model_name
    elif available:
        # ensemble = simple average of available model spam probabilities
        avg_conf = float(np.mean([v["confidence"] for v in available.values()]))
        chosen = {"label": "spam" if avg_conf >= 0.5 else "legitimate", "confidence": avg_conf}
        model_used = "ensemble"
    else:
        # No trained models found at all — fall back to a lightweight
        # rule-based heuristic so the API still returns something useful.
        from services.highlighter import find_suspicious_words
        hits = find_suspicious_words(text)
        heuristic_conf = min(0.95, 0.15 + 0.12 * len(hits))
        chosen = {"label": "spam" if heuristic_conf >= 0.5 else "legitimate", "confidence": heuristic_conf}
        model_used = "heuristic_fallback"
        comparison["heuristic_fallback"] = chosen

    return {
        "label": chosen["label"],
        "confidence": chosen["confidence"],
        "model_used": model_used,
        "model_comparison": comparison,
    }
