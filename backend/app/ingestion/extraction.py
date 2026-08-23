import pdfplumber
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"


def extract_text_from_pdf(pdf_path: Path) -> str:
    """Extrait le texte brut d'un PDF entier (toutes pages concaténées)."""
    pages = extract_pages(pdf_path)
    return "\n".join(pages)


def extract_pages(pdf_path: Path) -> list[str]:
    """
    Retourne le texte page par page.
    Gère les tableaux séparément (via extract_tables) pour éviter que
    pdfplumber n'aplatisse les colonnes dans le désordre lors de extract_text().
    """
    pages_text = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables()

            if tables:
                # Le document est structuré en tableau : on reconstruit ligne par ligne
                table_lines = []
                for table in tables:
                    for row in table:
                        row_text = " | ".join(
                            (cell.strip() if cell else "") for cell in row
                        )
                        if row_text.strip(" |"):
                            table_lines.append(row_text)
                page_text = "\n".join(table_lines)

                # On ajoute aussi le texte hors-tableau (titres, notes) s'il existe
                plain_text = page.extract_text() or ""
                if plain_text.strip():
                    page_text = plain_text + "\n" + page_text
            else:
                page_text = page.extract_text() or ""

            pages_text.append(page_text)

    return pages_text


if __name__ == "__main__":
    pdf_path = DATA_DIR / "Guide_ETAPE_1_optimise.pdf"
    pages = extract_pages(pdf_path)
    print(f"{len(pages)} pages extraites.")
    print("\nExtrait de la page 10 (format tableau attendu) :")
    print(pages[9][:600])