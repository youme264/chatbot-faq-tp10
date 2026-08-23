"""
Chatbot FAQ - Curriculum de l'Education de Base
Version Streamlit (deploiement Streamlit Community Cloud).
Reutilise le meme pipeline que l'application FastAPI/React.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "backend"))

import streamlit as st
from app.ingestion.extraction import extract_pages
from app.ingestion.chunking import chunk_pages
from app.ingestion.retrieval import TfidfRetriever

PDF_PATH = Path(__file__).parent / "backend" / "data" / "Guide_ETAPE_1_optimise.pdf"
TOP_K = 3

st.set_page_config(page_title="Chatbot FAQ - Curriculum", page_icon="", layout="wide")


@st.cache_resource(show_spinner="Chargement du document et du modele...")
def load_pipeline():
    from transformers import pipeline
    import torch

    torch.set_num_threads(1)

    pages = extract_pages(PDF_PATH)
    chunks = chunk_pages(pages)
    retriever = TfidfRetriever(chunks)

    qa = pipeline(
        "question-answering",
        model="cmarkea/distilcamembert-base-qa",
        tokenizer="cmarkea/distilcamembert-base-qa",
        device=-1,
    )
    return len(pages), chunks, retriever, qa


def repondre(question, retriever, qa):
    """Retourne la reponse et la trace complete du traitement."""
    results = retriever.search(question, top_k=TOP_K)
    candidats = []
    best_i, best_score = -1, -1

    for i, r in enumerate(results):
        c = r["chunk"]
        out = qa(question=question, context=c.text)
        candidats.append({
            "rang": i + 1,
            "page": c.page_number,
            "score_tfidf": round(r["score"], 4),
            "score_qa": round(out["score"], 4),
            "reponse": out["answer"].strip(),
            "passage": c.text,
        })
        if out["score"] > best_score:
            best_score, best_i = out["score"], i

    if best_i < 0:
        return {"reponse": "Aucune reponse trouvee.", "confiance": 0.0,
                "page": 0, "passage": "", "candidats": candidats, "retenu": None}

    g = candidats[best_i]
    return {
        "reponse": g["reponse"] or "Aucune reponse trouvee dans le document.",
        "confiance": g["score_qa"],
        "page": g["page"],
        "passage": g["passage"],
        "candidats": candidats,
        "retenu": best_i,
    }


def badge_confiance(score):
    if score >= 0.5:
        return "🟢 Confiance elevee"
    if score >= 0.2:
        return "🟠 Confiance moyenne"
    return "🔴 Confiance faible"


nb_pages, chunks, retriever, qa = load_pipeline()

if "historique" not in st.session_state:
    st.session_state.historique = []

with st.sidebar:
    st.title("📚 Chatbot FAQ")
    st.caption("Curriculum de l'Education de Base")
    mode = st.radio("Interface", ["Utilisateur", "Administration"])
    st.divider()
    st.metric("Pages indexees", nb_pages)
    st.metric("Passages indexes", len(chunks))
    if st.button("Nouvelle conversation"):
        st.session_state.historique = []
        st.rerun()

if mode == "Utilisateur":
    st.title("Assistant Curriculum Education de Base")
    st.caption("Pose une question sur le guide pedagogique Langue et Communication")

    for h in st.session_state.historique:
        with st.chat_message("user"):
            st.write(h["question"])
        with st.chat_message("assistant"):
            st.write(h["reponse"])
            col1, col2 = st.columns(2)
            col1.caption(f"{badge_confiance(h['confiance'])} ({h['confiance']})")
            col2.caption(f"📄 Page {h['page']}")
            with st.expander("Voir le passage source"):
                st.text(h["passage"])

    question = st.chat_input("Pose ta question sur le curriculum...")
    if question:
        with st.chat_message("user"):
            st.write(question)
        with st.chat_message("assistant"):
            with st.spinner("Recherche dans le document..."):
                res = repondre(question, retriever, qa)
            st.write(res["reponse"])
            col1, col2 = st.columns(2)
            col1.caption(f"{badge_confiance(res['confiance'])} ({res['confiance']})")
            col2.caption(f"📄 Page {res['page']}")
            with st.expander("Voir le passage source"):
                st.text(res["passage"])

        st.session_state.historique.append({"question": question, **res})

else:
    st.title("Administration - Tracabilite du traitement")

    tab1, tab2, tab3 = st.tabs(["Historique", "Document", "Passages indexes"])

    with tab1:
        if not st.session_state.historique:
            st.info("Aucune question posee pour l'instant. Passe en mode Utilisateur pour en poser une.")
        else:
            confs = [h["confiance"] for h in st.session_state.historique]
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Total", len(confs))
            c2.metric("Confiance moyenne", round(sum(confs) / len(confs), 3))
            c3.metric("Conf. elevee", sum(1 for c in confs if c >= 0.5))
            c4.metric("Conf. faible", sum(1 for c in confs if c < 0.2))
            st.divider()

            labels = [f"{i+1}. {h['question'][:60]}" for i, h in enumerate(st.session_state.historique)]
            choix = st.selectbox("Selectionne une question", labels)
            h = st.session_state.historique[labels.index(choix)]

            st.success(f"**Reponse retournee :** {h['reponse']}")
            st.caption(f"{badge_confiance(h['confiance'])} ({h['confiance']}) — Page {h['page']}")

            st.subheader("Traitement, etape par etape")

            st.markdown("**Etape 1 — Recherche des passages candidats**")
            st.caption(f"TF-IDF + similarite cosinus, top {TOP_K} passages retenus")

            st.markdown("**Etape 2 — Extraction de la reponse sur chaque candidat**")
            st.caption("Modele : cmarkea/distilcamembert-base-qa")

            for c in h["candidats"]:
                retenu = (c["rang"] - 1) == h["retenu"]
                titre = f"Candidat {c['rang']} — page {c['page']} — TF-IDF {c['score_tfidf']} — QA {c['score_qa']}"
                if retenu:
                    titre += "  ✅ RETENU"
                with st.expander(titre, expanded=retenu):
                    st.write(f"**Reponse extraite :** {c['reponse'] or '(aucune)'}")
                    st.text(c["passage"])

            st.markdown("**Etape 3 — Selection de la reponse finale**")
            st.caption(f"Critere : score QA le plus eleve — candidat {h['retenu'] + 1} retenu")

    with tab2:
        st.metric("Nom du fichier", "Guide_ETAPE_1_optimise.pdf")
        c1, c2 = st.columns(2)
        c1.metric("Pages", nb_pages)
        c2.metric("Passages indexes", len(chunks))
        st.info(
            "**Note methodologique** — Ce document est une version lineariser du guide original : "
            "les grilles de competences, dont les cellules etaient eclatees sur plusieurs lignes et "
            "colonnes, ont ete recomposees en enonces autonomes. Le contenu est inchange, seule la "
            "mise en forme a ete retraitee pour etre exploitable par un modele de question-reponse extractif."
        )

    with tab3:
        st.caption(f"{len(chunks)} passages generes a partir du document")
        n = st.slider("Nombre de passages a afficher", 10, 200, 50)
        for c in chunks[:n]:
            with st.expander(f"Passage {c.chunk_index} — page {c.page_number}"):
                st.text(c.text)