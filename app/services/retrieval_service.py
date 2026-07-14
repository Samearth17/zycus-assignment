import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.data.loader import load_knowledge_base


DOMAIN_KEYWORDS = {
    "authentication-sso": [
        "sso",
        "single sign-on",
        "saml",
        "login",
        "authenticate",
        "authentication",
        "idp",
    ],
    "onboarding-guide": [
        "onboarding",
        "new customer",
        "new organisation",
        "setup account",
        "provisioning",
        "getting started",
    ],
    "billing-and-plans": [
        "billing",
        "invoice",
        "payment",
        "plan",
        "subscription",
        "charge",
    ],
    "performance-and-integrations": [
        "latency",
        "slow",
        "performance",
        "integration",
        "webhook",
        "timeout",
    ],
}


class KnowledgeBaseRetriever:
    def __init__(self):
        self.documents = load_knowledge_base()

        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True,
        )

        document_contents = [
            (
                f"{document['title']} "
                f"{document['path']} "
                f"{document['content']}"
            )
            for document in self.documents
        ]

        self.document_vectors = self.vectorizer.fit_transform(document_contents)

    def retrieve(self, query: str, top_k: int = 3):
        if not query.strip():
            return []

        query_vector = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vector, self.document_vectors)[0]

        query_lower = query.lower()
        query_terms = {
            term
            for term in re.findall(r"[a-z0-9]+", query_lower)
            if len(term) > 2
        }
        final_scores = similarities.copy()

        for index, document in enumerate(self.documents):
            document_name = document["title"]
            document_text = (
                f"{document['title']} {document['path']} {document['content']}"
            ).lower()

            keywords = DOMAIN_KEYWORDS.get(document_name, [])
            matched_keywords = [
                keyword for keyword in keywords if keyword in query_lower
            ]

            keyword_boost = min(len(matched_keywords) * 0.08, 0.24)
            overlap_boost = min(len(query_terms & set(re.findall(r"[a-z0-9]+", document_text))), 8) * 0.01
            title_overlap_boost = 0.04 if any(term in document_name for term in query_terms) else 0.0

            final_scores[index] += keyword_boost + overlap_boost + title_overlap_boost

        ranked_indices = final_scores.argsort()[::-1][:top_k]

        results = []

        for index in ranked_indices:
            document = self.documents[index]
            results.append(
                {
                    "title": document["title"],
                    "path": document["path"],
                    "content": document["content"],
                    "similarity_score": round(float(similarities[index]), 4),
                    "retrieval_score": round(float(final_scores[index]), 4),
                    "keyword_hits": len(
                        [
                            keyword
                            for keyword in DOMAIN_KEYWORDS.get(document["title"], [])
                            if keyword in query_lower
                        ]
                    ),
                }
            )

        return results