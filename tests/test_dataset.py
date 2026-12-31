import json
from pathlib import Path


def test_faqs_dataset_integrity():
    data_path = Path("data/faqs.json")
    assert data_path.exists(), "data/faqs.json missing"

    faqs = json.loads(data_path.read_text(encoding="utf-8"))
    assert isinstance(faqs, list) and len(faqs) >= 20

    seen_ids = set()
    seen_questions = set()

    for item in faqs:
        assert "id" in item and "question" in item and "answer" in item
        assert item["id"] not in seen_ids, f"Duplicate id: {item['id']}"
        seen_ids.add(item["id"])

        q_norm = item["question"].strip().lower()
        assert q_norm and q_norm not in seen_questions, f"Duplicate/empty question: {item['question']}"
        seen_questions.add(q_norm)

        assert item["answer"].strip(), f"Empty answer for id {item['id']}"