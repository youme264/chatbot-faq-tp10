"""
Charge le document, les chunks, le retriever et le modèle QA une seule fois
au démarrage du serveur (au lieu de tout recharger à chaque requête).
"""
from app.ingestion.extraction import extract_pages, DATA_DIR
from app.ingestion.chunking import chunk_pages
from app.ingestion.retrieval import TfidfRetriever
from app.ingestion.qa import qa_pipeline

PDF_NAME = "Guide_ETAPE_1_optimise.pdf"

_state = None


def get_state():
    global _state
    if _state is None:
        pdf_path = DATA_DIR / PDF_NAME
        pages = extract_pages(pdf_path)
        chunks = chunk_pages(pages)
        _state = {
            "filename": PDF_NAME,
            "nb_pages": len(pages),
            "chunks": chunks,
            "retriever": TfidfRetriever(chunks),
            "qa_pipeline": qa_pipeline,
        }
    return _state