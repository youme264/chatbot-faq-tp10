from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

FRENCH_STOPWORDS = [
    "le", "la", "les", "de", "des", "du", "un", "une", "et", "à", "en",
    "au", "aux", "ce", "ces", "cette", "dans", "pour", "par", "sur",
    "est", "sont", "il", "elle", "que", "qui", "avec", "son", "sa", "ses",
    "se", "ne", "pas", "plus", "ou", "où", "d", "l", "qu", "s", "n",
]


class TfidfRetriever:
    def __init__(self, chunks):
        self.chunks = chunks
        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words=FRENCH_STOPWORDS,
            ngram_range=(1, 2),
        )
        texts = [c.text for c in chunks]
        self.tfidf_matrix = self.vectorizer.fit_transform(texts)

    def search(self, query: str, top_k: int = 3):
        query_vec = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vec, self.tfidf_matrix)[0]
        top_indices = scores.argsort()[::-1][:top_k]
        return [
            {"chunk": self.chunks[i], "score": float(scores[i])}
            for i in top_indices
        ]


if __name__ == "__main__":
    from app.ingestion.extraction import extract_pages, DATA_DIR
    from app.ingestion.chunking import chunk_pages

    pdf_path = DATA_DIR / "Guide_ETAPE_1_optimise.pdf"
    pages = extract_pages(pdf_path)
    chunks = chunk_pages(pages)

    retriever = TfidfRetriever(chunks)

    query = "Quelles sont les compétences de communication orale au CP ?"
    results = retriever.search(query, top_k=3)

    print(f"Question : {query}\n")
    for r in results:
        c = r["chunk"]
        print(f"Score : {r['score']:.3f} | Page {c.page_number}")
        print(c.text[:200])
        print("-" * 60)