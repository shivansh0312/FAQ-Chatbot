import json
from difflib import SequenceMatcher
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.preprocess import preprocess_text

GREETINGS = {
    "hi", "hello", "hey", "namaste", "good morning", "good afternoon", "good evening"
}


class FAQChatbot:
    def __init__(self, data_path: str = "data/faqs.json", threshold: float = 0.2):
        self.threshold = threshold
        self.faqs = json.loads(Path(data_path).read_text(encoding="utf-8"))
        self.faqs = [item for item in self.faqs if isinstance(item, dict) and "question" in item and "answer" in item]
        self.categories = sorted({item.get("category", "General") for item in self.faqs})

        self.questions = [item["question"] for item in self.faqs]
        self.answers = [item["answer"] for item in self.faqs]
        self.faq_categories = [item.get("category", "General") for item in self.faqs]

        self.processed_questions = [preprocess_text(q) for q in self.questions]
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2))
        self.tfidf_matrix = self.vectorizer.fit_transform(self.processed_questions)

    def _fuzzy_score(self, query_clean: str, candidate_clean: str) -> float:
        if not query_clean or not candidate_clean:
            return 0.0
        return SequenceMatcher(None, query_clean, candidate_clean).ratio()

    def get_response(
        self,
        user_query: str,
        category: str = "All",
        threshold: float | None = None,
    ) -> dict:
        active_threshold = self.threshold if threshold is None else threshold
        cleaned = (user_query or "").strip()

        if not cleaned:
            return {
                "answer": "Please type a question.",
                "matched_question": None,
                "category": None,
                "score": 0.0,
                "suggestions": [],
            }

        if cleaned.lower() in GREETINGS:
            return {
                "answer": "Hello! Ask me anything about orders, refunds, payments, shipping, or account.",
                "matched_question": None,
                "category": "Greeting",
                "score": 1.0,
                "suggestions": [],
            }

        processed_query = preprocess_text(cleaned)
        query_vec = self.vectorizer.transform([processed_query])
        tfidf_scores = cosine_similarity(query_vec, self.tfidf_matrix)[0]

        candidate_indices = [
            i for i, cat in enumerate(self.faq_categories)
            if category == "All" or cat == category
        ]
        if not candidate_indices:
            candidate_indices = list(range(len(self.faqs)))

        combined = []
        for idx in candidate_indices:
            fuzzy = self._fuzzy_score(processed_query, self.processed_questions[idx])
            score = 0.75 * float(tfidf_scores[idx]) + 0.25 * fuzzy
            combined.append((idx, score))

        combined.sort(key=lambda x: x[1], reverse=True)
        best_idx, best_score = combined[0]

        suggestions = [
            {
                "question": self.questions[idx],
                "category": self.faq_categories[idx],
                "score": round(score, 3),
            }
            for idx, score in combined[:3]
        ]

        if best_score < active_threshold:
            return {
                "answer": "Sorry, I could not find a confident match. Try a related FAQ below or contact support@example.com.",
                "matched_question": None,
                "category": self.faq_categories[best_idx],
                "score": round(best_score, 3),
                "suggestions": suggestions,
            }

        return {
            "answer": self.answers[best_idx],
            "matched_question": self.questions[best_idx],
            "category": self.faq_categories[best_idx],
            "score": round(best_score, 3),
            "suggestions": suggestions,
        }