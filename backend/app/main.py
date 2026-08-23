from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from app.api.routes import router
from app.database import init_db

app = FastAPI(title="Chatbot FAQ - Curriculum Education de Base")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()
app.include_router(router)

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

if (STATIC_DIR / "user").exists():
    app.mount("/user", StaticFiles(directory=STATIC_DIR / "user", html=True), name="user")
if (STATIC_DIR / "admin").exists():
    app.mount("/admin", StaticFiles(directory=STATIC_DIR / "admin", html=True), name="admin")


@app.get("/")
def root():
    return RedirectResponse(url="/user")