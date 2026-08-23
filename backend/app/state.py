"""
Charge le document, les chunks, le retriever et le modele QA une seule fois.
Optimise pour un environnement contraint en memoire (512 Mo).
"""
import gc
import torch
from app.ingestion.extraction import extract_pages, DATA_DIR
from app.ingestion.chunking import chunk_pages
from app.ingestion.retrieval import TfidfRetriever

PDF_NAME = "Guide_ETAPE_1_optimise.pdf"

_state = None


def get_state():
    global _state
    if _state is None:
        from transformers import pipeline

        torch.set_num_threads(1)

        pdf_path = DATA_DIR / PDF_NAME
        pages = extract_pages(pdf_path)
        chunks = chunk_pages(pages)
        nb_pages = len(pages)

        del pages
        gc.collect()

        qa_pipeline = pipeline(
            "question-answering",
            model="cmarkea/distilcamembert-base-qa",
            tokenizer="cmarkea/distilcamembert-base-qa",
            device=-1,
        )

        _state = {
            "filename": PDF_NAME,
            "nb_pages": nb_pages,
            "chunks": chunks,
            "retriever": TfidfRetriever(chunks),
            "qa_pipeline": qa_pipeline,
        }
        gc.collect()

    return _state