import os
import json
import torch
from pathlib import Path
from typing import List, Dict, Tuple
from torch.utils.data import Dataset, DataLoader
from torch.optim import AdamW
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    get_linear_schedule_with_warmup
)
from sklearn.metrics import accuracy_score, f1_score, classification_report

# Global Config
BASE_MODEL_NAME = "dbmdz/bert-base-turkish-cased"
MAX_LEN = 256
BATCH_SIZE = 16
EPOCHS = 3
LEARNING_RATE = 2e-5

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "trained_models"

# PyTorch Custom Dataset Class
class TextClassificationDataset(Dataset):
    def __init__(self, texts: List[str], labels: List[int], tokenizer, max_len: int = MAX_LEN):
        self.texts = texts
        self.labels = labels
        self.tokenizer = tokenizer
        self.max_len = max_len

    def __len__(self):
        return len(self.texts)

    def __getitem__(self, item):
        text = str(self.texts[item])
        label = self.labels[item]

        encoding = self.tokenizer(
            text,
            truncation=True,
            max_length=self.max_len,
            padding="max_length",
            return_tensors="pt"
        )

        return {
            "input_ids": encoding["input_ids"].flatten(),
            "attention_mask": encoding["attention_mask"].flatten(),
            "labels": torch.tensor(label, dtype=torch.long)
        }

def load_jsonl(file_path: Path) -> Tuple[List[str], List[int]]:
    texts, labels = [], []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                item = json.loads(line)
                texts.append(item["text"])
                labels.append(item["label"])
    return texts, labels

def train_single_model(
    model_type: str,
    train_file: Path,
    test_file: Path,
    num_labels: int,
    output_dir: Path,
    device: torch.device
):
    print(f"\n==========================================")
    print(f" TRAINING BERTurk MODEL: {model_type.upper()}")
    print(f"==========================================")
    print(f"[+] Loading dataset from {train_file.name} & {test_file.name}...")

    train_texts, train_labels = load_jsonl(train_file)
    test_texts, test_labels = load_jsonl(test_file)

    print(f" -> Train Samples: {len(train_texts)}, Test Samples: {len(test_texts)}")

    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL_NAME)
    model = AutoModelForSequenceClassification.from_pretrained(
        BASE_MODEL_NAME,
        num_labels=num_labels
    )
    model.to(device)

    train_dataset = TextClassificationDataset(train_texts, train_labels, tokenizer)
    test_dataset = TextClassificationDataset(test_texts, test_labels, tokenizer)

    train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=BATCH_SIZE, shuffle=False)

    optimizer = AdamW(model.parameters(), lr=LEARNING_RATE, weight_decay=0.01)
    total_steps = len(train_loader) * EPOCHS
    scheduler = get_linear_schedule_with_warmup(
        optimizer,
        num_warmup_steps=int(total_steps * 0.1),
        num_training_steps=total_steps
    )

    print(f"[+] Starting training for {EPOCHS} epochs on {device}...")
    
    for epoch in range(1, EPOCHS + 1):
        model.train()
        total_train_loss = 0.0

        for batch in train_loader:
            input_ids = batch["input_ids"].to(device)
            attention_mask = batch["attention_mask"].to(device)
            labels = batch["labels"].to(device)

            model.zero_grad()
            outputs = model(
                input_ids=input_ids,
                attention_mask=attention_mask,
                labels=labels
            )

            loss = outputs.loss
            total_train_loss += loss.item()

            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()
            scheduler.step()

        avg_train_loss = total_train_loss / len(train_loader)
        print(f" Epoch {epoch}/{EPOCHS} — Loss: {avg_train_loss:.4f}")

    # Evaluation on Test Set
    print("\n[+] Evaluating model on Test Set...")
    model.eval()
    all_preds = []
    all_targets = []

    with torch.no_grad():
        for batch in test_loader:
            input_ids = batch["input_ids"].to(device)
            attention_mask = batch["attention_mask"].to(device)
            labels = batch["labels"].to(device)

            outputs = model(input_ids=input_ids, attention_mask=attention_mask)
            preds = torch.argmax(outputs.logits, dim=1)

            all_preds.extend(preds.cpu().numpy())
            all_targets.extend(labels.cpu().numpy())

    acc = accuracy_score(all_targets, all_preds)
    f1 = f1_score(all_targets, all_preds, average="weighted")

    print(f"\n[PASS] Evaluation Results ({model_type.upper()}):")
    print(f" -> Accuracy: {acc * 100:.2f}%")
    print(f" -> Weighted F1-Score: {f1 * 100:.2f}%")
    print("\nClassification Report:")
    print(classification_report(all_targets, all_preds))

    # Save fine-tuned model & tokenizer
    output_dir.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(output_dir)
    tokenizer.save_pretrained(output_dir)
    print(f"[PASS] Saved fine-tuned model & tokenizer to: {output_dir}\n")

def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[+] Active PyTorch Device: {device}")

    # 1. Train Category Model (5 classes)
    cat_output = MODELS_DIR / "category_model"
    train_single_model(
        model_type="Category",
        train_file=DATA_DIR / "category_train.jsonl",
        test_file=DATA_DIR / "category_test.jsonl",
        num_labels=5,
        output_dir=cat_output,
        device=device
    )

    # 2. Train Sentiment Model (3 classes)
    sent_output = MODELS_DIR / "sentiment_model"
    train_single_model(
        model_type="Sentiment",
        train_file=DATA_DIR / "sentiment_train.jsonl",
        test_file=DATA_DIR / "sentiment_test.jsonl",
        num_labels=3,
        output_dir=sent_output,
        device=device
    )

    print("==========================================")
    print(" ALL BERTurk MODELS TRAINED & SAVED!     ")
    print("==========================================")

if __name__ == "__main__":
    main()
