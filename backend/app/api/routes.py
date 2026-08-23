from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.api.schemas import (
    ChatRequest, ChatResponse, ChunkInfo, DocumentInfo,
    ConversationItem, StatsInfo,
)
from app.state import get_state
from app.database import get_db, Conversation
from sqlalchemy import func

router = APIRouter(prefix="/api", tags=["chat"])

TOP_K = 3


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="La question ne peut pas être vide.")

    state = get_state()

    # ETAPE 1 — Retrieval TF-IDF
    results = state["retriever"].search(request.question, top_k=TOP_K)
    candidats = []

    # ETAPE 2 — QA extractif sur chaque candidat
    best_idx, best_score = -1, -1
    for i, r in enumerate(results):
        chunk = r["chunk"]
        qa = state["qa_pipeline"](question=request.question, context=chunk.text)
        candidats.append({
            "rang": i + 1,
            "chunk_index": chunk.chunk_index,
            "page": chunk.page_number,
            "score_tfidf": round(r["score"], 4),
            "reponse_extraite": qa["answer"].strip(),
            "score_qa": round(qa["score"], 4),
            "passage": chunk.text,
            "retenu": False,
        })
        if qa["score"] > best_score:
            best_score, best_idx = qa["score"], i

    # ETAPE 3 — Sélection du meilleur
    if best_idx >= 0:
        candidats[best_idx]["retenu"] = True
        gagnant = candidats[best_idx]
        reponse = gagnant["reponse_extraite"] or "Aucune réponse trouvée dans le document."
        confiance = gagnant["score_qa"]
        page = gagnant["page"]
        passage = gagnant["passage"]
    else:
        reponse, confiance, page, passage = "Aucune réponse trouvée.", 0.0, 0, ""

    trace = {
        "etape_1_retrieval": {
            "methode": "TF-IDF + similarité cosinus",
            "top_k": TOP_K,
            "nb_candidats": len(candidats),
        },
        "etape_2_qa": {
            "modele": "cmarkea/distilcamembert-base-qa",
            "candidats": candidats,
        },
        "etape_3_selection": {
            "critere": "score QA le plus élevé",
            "rang_retenu": best_idx + 1 if best_idx >= 0 else None,
        },
    }

    conv = Conversation(
        question=request.question,
        reponse=reponse,
        confiance=confiance,
        page_source=page,
        passage_source=passage,
        trace=trace,
    )
    db.add(conv)
    db.commit()

    return ChatResponse(
        reponse=reponse,
        confiance=confiance,
        page_source=page,
        passage_source=passage,
    )


@router.get("/admin/document", response_model=DocumentInfo)
def document_info():
    state = get_state()
    return DocumentInfo(
        filename=state["filename"],
        nb_pages=state["nb_pages"],
        nb_chunks=len(state["chunks"]),
    )


@router.get("/admin/chunks", response_model=list[ChunkInfo])
def list_chunks(limit: int = 100, offset: int = 0):
    state = get_state()
    chunks = state["chunks"][offset:offset + limit]
    return [
        ChunkInfo(chunk_index=c.chunk_index, page_number=c.page_number, apercu=c.text[:200])
        for c in chunks
    ]


@router.get("/admin/conversations")
def conversations(db: Session = Depends(get_db)):
    rows = db.query(Conversation).order_by(Conversation.id.desc()).limit(200).all()
    return [
        {
            "id": c.id,
            "question": c.question,
            "reponse": c.reponse,
            "confiance": c.confiance,
            "page_source": c.page_source,
            "created_at": c.created_at.isoformat() if c.created_at else None,
        }
        for c in rows
    ]


@router.get("/admin/conversations/{conv_id}")
def conversation_detail(conv_id: int, db: Session = Depends(get_db)):
    c = db.query(Conversation).filter(Conversation.id == conv_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Conversation introuvable")
    return {
        "id": c.id,
        "question": c.question,
        "reponse": c.reponse,
        "confiance": c.confiance,
        "page_source": c.page_source,
        "passage_source": c.passage_source,
        "trace": c.trace,
        "created_at": c.created_at.isoformat() if c.created_at else None,
    }


@router.get("/admin/stats", response_model=StatsInfo)
def stats(db: Session = Depends(get_db)):
    total = db.query(func.count(Conversation.id)).scalar() or 0
    moyenne = db.query(func.avg(Conversation.confiance)).scalar() or 0
    elevee = db.query(func.count(Conversation.id)).filter(Conversation.confiance >= 0.5).scalar() or 0
    faible = db.query(func.count(Conversation.id)).filter(Conversation.confiance < 0.2).scalar() or 0
    return StatsInfo(
        total=total,
        confiance_moyenne=round(float(moyenne), 3),
        confiance_elevee=elevee,
        confiance_faible=faible,
    )