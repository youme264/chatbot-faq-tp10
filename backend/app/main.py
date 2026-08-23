from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router
from app.database import init_db

app = FastAPI(title="Chatbot FAQ — Curriculum Éducation de Base")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()
app.include_router(router)


@app.get("/")
def root():
    return {"status": "ok", "message": "Backend Chatbot FAQ opérationnel"}