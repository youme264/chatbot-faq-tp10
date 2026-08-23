from app.ingestion.extraction import extract_pages, DATA_DIR
from app.ingestion.chunking import chunk_pages
from app.ingestion.qa import qa_pipeline
from app.ingestion.eval_dataset import EVAL_DATASET
from app.ingestion.evaluation import evaluate

pdf_path = DATA_DIR / "Guide_ETAPE_1_optimise.pdf"
pages = extract_pages(pdf_path)
chunks = chunk_pages(pages)

# On regroupe les chunks par page pour retrouver facilement le "bon" contexte
chunks_by_page = {}
for c in chunks:
    chunks_by_page.setdefault(c.page_number, []).append(c.text)

predictions = []
references = []

print("Test ORACLE : on donne directement la bonne page au modèle QA\n")
for item in EVAL_DATASET:
    page_text = " ".join(chunks_by_page.get(item["page"], [""]))
    if not page_text.strip():
        predictions.append("")
        references.append(item["reponse_reference"])
        continue

    result = qa_pipeline(question=item["question"], context=page_text[:2000])
    predictions.append(result["answer"])
    references.append(item["reponse_reference"])
    print(f"Q: {item['question']}")
    print(f"  Référence : {item['reponse_reference']}")
    print(f"  Prédite   : {result['answer']} (confiance: {result['score']:.3f})")
    print()

metrics = evaluate(predictions, references)
print("="*60)
print(f"[ORACLE] Exact Match moyen : {metrics['exact_match_moyen']}")
print(f"[ORACLE] F1 moyen           : {metrics['f1_moyen']}")