from pydantic import BaseModel


class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    reponse: str
    confiance: float
    page_source: int
    passage_source: str


class ChunkInfo(BaseModel):
    chunk_index: int
    page_number: int
    apercu: str


class DocumentInfo(BaseModel):
    filename: str
    nb_pages: int
    nb_chunks: int


class ConversationItem(BaseModel):
    id: int
    question: str
    reponse: str
    confiance: float
    page_source: int | None = None
    created_at: str | None = None


class StatsInfo(BaseModel):
    total: int
    confiance_moyenne: float
    confiance_elevee: int
    confiance_faible: int