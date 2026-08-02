"""
Trains TF-IDF + Multinomial Naive Bayes spam classifier.
Run from backend/: python models_training/train_tfidf_nb.py
Outputs: models/spam_tfidf.pkl, models/spam_nb.pkl
"""
import os
import pickle
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "raw", "emails.csv")
MODELS_DIR = os.path.join(BASE_DIR, "models")


def main():
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(
            f"{DATA_PATH} not found. Run `python data/generate_sample_dataset.py` first, "
            "or drop the real Kaggle dataset there as label,text columns."
        )
    os.makedirs(MODELS_DIR, exist_ok=True)

    df = pd.read_csv(DATA_PATH).dropna()
    df["label_bin"] = (df["label"].str.lower() == "spam").astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        df["text"], df["label_bin"], test_size=0.2, random_state=42, stratify=df["label_bin"]
    )

    vectorizer = TfidfVectorizer(
        max_features=5000, ngram_range=(1, 2), stop_words="english", sublinear_tf=True
    )
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    clf = MultinomialNB()
    clf.fit(X_train_vec, y_train)

    preds = clf.predict(X_test_vec)
    print("Accuracy:", accuracy_score(y_test, preds))
    print(classification_report(y_test, preds, target_names=["ham", "spam"]))

    with open(os.path.join(MODELS_DIR, "spam_tfidf.pkl"), "wb") as f:
        pickle.dump(vectorizer, f)
    with open(os.path.join(MODELS_DIR, "spam_nb.pkl"), "wb") as f:
        pickle.dump(clf, f)

    print(f"Saved vectorizer -> {MODELS_DIR}/spam_tfidf.pkl")
    print(f"Saved classifier -> {MODELS_DIR}/spam_nb.pkl")


if __name__ == "__main__":
    main()
