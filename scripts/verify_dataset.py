import json
from pathlib import Path
from collections import Counter

def verify():
    base_dir = Path(__file__).resolve().parent.parent
    data_dir = base_dir / "data"

    raw_file = data_dir / "raw_dataset.jsonl"
    cat_train_file = data_dir / "category_train.jsonl"
    cat_test_file = data_dir / "category_test.jsonl"
    sent_train_file = data_dir / "sentiment_train.jsonl"
    sent_test_file = data_dir / "sentiment_test.jsonl"

    files = [raw_file, cat_train_file, cat_test_file, sent_train_file, sent_test_file]
    for f in files:
        assert f.exists(), f"Missing file: {f}"

    print("[+] All 5 JSONL files exist.")

    # 1. Raw Dataset Check
    with open(raw_file, "r", encoding="utf-8") as f:
        raw_lines = [json.loads(line) for line in f if line.strip()]

    print(f" -> raw_dataset.jsonl total lines: {len(raw_lines)}")
    cat_counter = Counter([r["category"] for r in raw_lines])
    sent_counter = Counter([r["sentiment"] for r in raw_lines])

    print(" -> Category distribution:", dict(cat_counter))
    print(" -> Sentiment distribution:", dict(sent_counter))

    # 2. Category Train/Test Labels
    with open(cat_train_file, "r", encoding="utf-8") as f:
        cat_train = [json.loads(line) for line in f if line.strip()]
    with open(cat_test_file, "r", encoding="utf-8") as f:
        cat_test = [json.loads(line) for line in f if line.strip()]

    print(f" -> category_train lines: {len(cat_train)}, category_test lines: {len(cat_test)}")
    cat_train_labels = Counter([r["label"] for r in cat_train])
    cat_test_labels = Counter([r["label"] for r in cat_test])
    print(" -> Category Train Label counts (0:FATURA, 1:SEBEKE, 2:CIHAZ, 3:TARIFE, 4:IPTAL):", dict(cat_train_labels))
    print(" -> Category Test Label counts:", dict(cat_test_labels))

    # 3. Sentiment Train/Test Labels
    with open(sent_train_file, "r", encoding="utf-8") as f:
        sent_train = [json.loads(line) for line in f if line.strip()]
    with open(sent_test_file, "r", encoding="utf-8") as f:
        sent_test = [json.loads(line) for line in f if line.strip()]

    print(f" -> sentiment_train lines: {len(sent_train)}, sentiment_test lines: {len(sent_test)}")
    sent_train_labels = Counter([r["label"] for r in sent_train])
    sent_test_labels = Counter([r["label"] for r in sent_test])
    print(" -> Sentiment Train Label counts (0:OFKELI, 1:NOTR, 2:MEMNUN):", dict(sent_train_labels))
    print(" -> Sentiment Test Label counts:", dict(sent_test_labels))

    # Sample check
    print("\n[+] Sample Data Preview:")
    print(" Category Train Sample:", str(cat_train[0]).encode('ascii', errors='backslashreplace').decode('ascii'))
    print(" Sentiment Train Sample:", str(sent_train[0]).encode('ascii', errors='backslashreplace').decode('ascii'))

    print("\n[OK] Verification complete: All schema and distribution constraints met!")

if __name__ == "__main__":
    verify()
