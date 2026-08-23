from transformers import pipeline

qa_pipeline = pipeline(
    "question-answering",
    model="cmarkea/distilcamembert-base-qa",
    tokenizer="cmarkea/distilcamembert-base-qa",
)


def answer_question(question: str, retriever, top_k: int = 3):
    """
    Récupère les top_k passages les plus pertinents (TF-IDF),
    puis applique le QA extractif sur chacun et garde la meilleure réponse.
    """
    results = retriever.search(question, top_k=top_k)

    best_answer = None
    best_score = -1
    best_page = None

    for r in results:
        chunk = r["chunk"]
        qa_result = qa_pipeline(question=question, context=chunk.text)

        if qa_result["score"] > best_score:
            best_score = qa_result["score"]
            best_answer = qa_result["answer"]
            best_page = chunk.page_number

    return {
        "reponse": best_answer,
        "confiance": round(best_score, 3),
        "page_source": best_page,
    }


if __name__ == "__main__":
    from app.ingestion.extraction import extract_pages, DATA_DIR
    from app.ingestion.chunking import chunk_pages
    from app.ingestion.retrieval import TfidfRetriever

    pdf_path = DATA_DIR / "Guide_ETAPE_1_optimise.pdf"
    pages = extract_pages(pdf_path)
    chunks = chunk_pages(pages)
    retriever = TfidfRetriever(chunks)

    question = "Quelles sont les compétences de communication orale au CP ?"
    result = answer_question(question, retriever)

    print(f"Question : {question}")
    print(f"Réponse  : {result['reponse']}")
    print(f"Confiance: {result['confiance']}")
    print(f"Page     : {result['page_source']}")