"""
Trains an LSTM spam classifier on tokenized text sequences.
Run from backend/: python models_training/train_lstm.py
Outputs: models/spam_lstm.h5, models/tokenizer.pkl
"""
import os
import pickle
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Embedding, LSTM, Dense, Dropout, Bidirectional
from tensorflow.keras.callbacks import EarlyStopping

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "raw", "emails.csv")
MODELS_DIR = os.path.join(BASE_DIR, "models")

MAX_WORDS = 10000
MAX_LEN = 200
EMBED_DIM = 64


def main():
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(
            f"{DATA_PATH} not found. Run `python data/generate_sample_dataset.py` first."
        )
    os.makedirs(MODELS_DIR, exist_ok=True)

    df = pd.read_csv(DATA_PATH).dropna()
    df["label_bin"] = (df["label"].str.lower() == "spam").astype(int)

    tokenizer = Tokenizer(num_words=MAX_WORDS, oov_token="<OOV>")
    tokenizer.fit_on_texts(df["text"])
    sequences = tokenizer.texts_to_sequences(df["text"])
    X = pad_sequences(sequences, maxlen=MAX_LEN, padding="post", truncating="post")
    y = df["label_bin"].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = Sequential([
        Embedding(MAX_WORDS, EMBED_DIM, input_length=MAX_LEN),
        Bidirectional(LSTM(64, return_sequences=False)),
        Dropout(0.4),
        Dense(32, activation="relu"),
        Dropout(0.3),
        Dense(1, activation="sigmoid"),
    ])
    model.compile(optimizer="adam", loss="binary_crossentropy", metrics=["accuracy"])
    model.summary()

    es = EarlyStopping(monitor="val_loss", patience=3, restore_best_weights=True)
    model.fit(
        X_train, y_train,
        validation_data=(X_test, y_test),
        epochs=15,
        batch_size=32,
        callbacks=[es],
    )

    loss, acc = model.evaluate(X_test, y_test)
    print(f"Test accuracy: {acc:.4f}")

    model.save(os.path.join(MODELS_DIR, "spam_lstm.h5"))
    with open(os.path.join(MODELS_DIR, "tokenizer.pkl"), "wb") as f:
        pickle.dump(tokenizer, f)

    print(f"Saved model -> {MODELS_DIR}/spam_lstm.h5")
    print(f"Saved tokenizer -> {MODELS_DIR}/tokenizer.pkl")


if __name__ == "__main__":
    main()
