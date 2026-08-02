"""
Fine-tunes DistilBERT (HuggingFace) for spam classification.
Run from backend/: python models_training/train_bert.py
Outputs: models/spam_bert/ (HF model + tokenizer directory)

Note: this is the heaviest of the three models. On CPU-only machines,
reduce EPOCHS / dataset size, or train on Colab/Kaggle GPU and copy the
resulting models/spam_bert/ folder into this project.
"""
import os
import pandas as pd
import numpy as np
import torch
from sklearn.model_selection import train_test_split
from transformers import (
    DistilBertTokenizerFast,
    DistilBertForSequenceClassification,
    Trainer,
    TrainingArguments,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "raw", "emails.csv")
MODELS_DIR = os.path.join(BASE_DIR, "models", "spam_bert")

MODEL_NAME = "distilbert-base-uncased"
MAX_LEN = 128
EPOCHS = 3


class SpamDataset(torch.utils.data.Dataset):
    def __init__(self, encodings, labels):
        self.encodings = encodings
        self.labels = labels

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        item = {k: torch.tensor(v[idx]) for k, v in self.encodings.items()}
        item["labels"] = torch.tensor(self.labels[idx])
        return item


def main():
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(
            f"{DATA_PATH} not found. Run `python data/generate_sample_dataset.py` first."
        )
    os.makedirs(MODELS_DIR, exist_ok=True)

    df = pd.read_csv(DATA_PATH).dropna()
    df["label_bin"] = (df["label"].str.lower() == "spam").astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        df["text"].tolist(), df["label_bin"].tolist(), test_size=0.2, random_state=42
    )

    tokenizer = DistilBertTokenizerFast.from_pretrained(MODEL_NAME)
    train_enc = tokenizer(X_train, truncation=True, padding=True, max_length=MAX_LEN)
    test_enc = tokenizer(X_test, truncation=True, padding=True, max_length=MAX_LEN)

    train_ds = SpamDataset(train_enc, y_train)
    test_ds = SpamDataset(test_enc, y_test)

    model = DistilBertForSequenceClassification.from_pretrained(MODEL_NAME, num_labels=2)

    args = TrainingArguments(
        output_dir=os.path.join(BASE_DIR, "models", "bert_checkpoints"),
        num_train_epochs=EPOCHS,
        per_device_train_batch_size=16,
        per_device_eval_batch_size=32,
        eval_strategy="epoch",
        save_strategy="no",
        logging_steps=10,
        learning_rate=5e-5,
        weight_decay=0.01,
    )

    trainer = Trainer(model=model, args=args, train_dataset=train_ds, eval_dataset=test_ds)
    trainer.train()

    metrics = trainer.evaluate()
    print("Eval metrics:", metrics)

    model.save_pretrained(MODELS_DIR)
    tokenizer.save_pretrained(MODELS_DIR)
    print(f"Saved DistilBERT model + tokenizer -> {MODELS_DIR}")


if __name__ == "__main__":
    main()
