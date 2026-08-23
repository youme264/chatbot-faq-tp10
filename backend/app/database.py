import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, Column, Integer, Text, Float, DateTime, JSON
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.sql import func

load_dotenv()

# PostgreSQL en local, SQLite en production (Hugging Face Space)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./conversations.db")

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    question = Column(Text, nullable=False)
    reponse = Column(Text, nullable=False)
    confiance = Column(Float, nullable=False)
    page_source = Column(Integer)
    passage_source = Column(Text)
    trace = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()