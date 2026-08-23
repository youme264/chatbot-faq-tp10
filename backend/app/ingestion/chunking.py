import re
from dataclasses import dataclass

CHUNK_SIZE = 500
CHUNK_OVERLAP = 100


@dataclass
class Chunk:
    text: str
    page_number: int
    chunk_index: int


def is_low_value_chunk(text: str) -> bool:
    """Filtre les chunks peu informatifs : table des matières, en-têtes très courts."""
    text_lower = text.lower()
    if "table des matières" in text_lower or "préambule" in text_lower[:50]:
        return True
    if len(text.strip()) < 80:  # chunk trop court pour être exploitable
        return True
    return False


def chunk_pages(pages: list[str]) -> list[Chunk]:
    """
    Découpe chaque page en chunks, en gardant le numéro de page d'origine.
    Le découpage se fait ligne par ligne : dans le document linéarisé,
    chaque énoncé de compétence occupe une ligne autonome.
    """
    all_chunks = []
    global_index = 0

    for page_num, page_text in enumerate(pages, start=1):
        if not page_text.strip():
            continue

        paragraphs = [p.strip() for p in page_text.split("\n") if p.strip()]
        current = ""

        for para in paragraphs:
            if len(current) + len(para) <= CHUNK_SIZE:
                current += ("\n" if current else "") + para
            else:
                if current:
                    all_chunks.append(Chunk(text=current, page_number=page_num, chunk_index=global_index))
                    global_index += 1
                overlap_text = current[-CHUNK_OVERLAP:] if current else ""
                current = overlap_text + "\n" + para if overlap_text else para

        if current:
            all_chunks.append(Chunk(text=current, page_number=page_num, chunk_index=global_index))
            global_index += 1

    all_chunks = [c for c in all_chunks if not is_low_value_chunk(c.text)]

    # Ré-indexer proprement après filtrage
    for i, c in enumerate(all_chunks):
        c.chunk_index = i

    return all_chunks


if __name__ == "__main__":
    from app.ingestion.extraction import extract_pages, DATA_DIR

    pdf_path = DATA_DIR / "Guide_ETAPE_1_optimise.pdf"
    pages = extract_pages(pdf_path)
    chunks = chunk_pages(pages)

    print(f"{len(chunks)} chunks générés sur {len(pages)} pages (après filtrage).")
    print(f"\nExemple (chunk {chunks[10].chunk_index}, page {chunks[10].page_number}) :")
    print(chunks[10].text[:300])