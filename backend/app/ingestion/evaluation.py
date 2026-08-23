import re
import string


def normalize_text(text: str) -> str:
    """Normalise le texte pour la comparaison : minuscules, sans ponctuation, sans espaces superflus."""
    text = text.lower()
    text = "".join(ch for ch in text if ch not in string.punctuation)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def exact_match(prediction: str, reference: str) -> int:
    return int(normalize_text(prediction) == normalize_text(reference))


def f1_score(prediction: str, reference: str) -> float:
    pred_tokens = normalize_text(prediction).split()
    ref_tokens = normalize_text(reference).split()

    if not pred_tokens or not ref_tokens:
        return 0.0

    common = {}
    for token in pred_tokens:
        common[token] = min(pred_tokens.count(token), ref_tokens.count(token))
    num_common = sum(common.values())

    if num_common == 0:
        return 0.0

    precision = num_common / len(pred_tokens)
    recall = num_common / len(ref_tokens)
    return 2 * precision * recall / (precision + recall)


def evaluate(predictions: list[str], references: list[str]) -> dict:
    """predictions et references doivent être alignées (même ordre, même longueur)."""
    em_scores = [exact_match(p, r) for p, r in zip(predictions, references)]
    f1_scores = [f1_score(p, r) for p, r in zip(predictions, references)]

    return {
        "exact_match_moyen": round(sum(em_scores) / len(em_scores), 3),
        "f1_moyen": round(sum(f1_scores) / len(f1_scores), 3),
        "details": [
            {"em": em, "f1": round(f1, 3)}
            for em, f1 in zip(em_scores, f1_scores)
        ],
    }


if __name__ == "__main__":
    from app.ingestion.extraction import extract_pages, DATA_DIR
    from app.ingestion.chunking import chunk_pages
    from app.ingestion.retrieval import TfidfRetriever
    from app.ingestion.qa import answer_question
    from app.ingestion.eval_dataset import EVAL_DATASET

    pdf_path = DATA_DIR / "Guide_ETAPE_1_optimise.pdf"
    pages = extract_pages(pdf_path)
    chunks = chunk_pages(pages)
    retriever = TfidfRetriever(chunks)

    predictions = []
    references = []

    print("Évaluation en cours sur 20 questions...\n")
    for item in EVAL_DATASET:
        result = answer_question(item["question"], retriever)
        predictions.append(result["reponse"])
        references.append(item["reponse_reference"])
        print(f"Q: {item['question']}")
        print(f"  Référence : {item['reponse_reference']}")
        print(f"  Prédite   : {result['reponse']} (confiance: {result['confiance']}, page trouvée: {result['page_source']}, page attendue: {item['page']})")
        print()

    metrics = evaluate(predictions, references)
    print("="*60)
    print(f"Exact Match moyen : {metrics['exact_match_moyen']}")
    print(f"F1 moyen           : {metrics['f1_moyen']}")