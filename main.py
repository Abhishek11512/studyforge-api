import os
from datetime import datetime

import httpx
from fastapi import Depends, FastAPI, Header, HTTPException
from google.genai import errors
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from sqlalchemy import JSON, ForeignKey, create_engine, func, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

import ai as gsm

app = FastAPI()
engine = create_engine("sqlite:///notes.db", connect_args={"check_same_thread": False})
sessionLocal = sessionmaker(engine)


class Base(DeclarativeBase):
    pass


class Note(Base):
    __tablename__ = "notes"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    content: Mapped[str]


class StudyRecord(Base):
    __tablename__ = "study_records"
    id: Mapped[int] = mapped_column(primary_key=True)
    note_id: Mapped[int] = mapped_column(ForeignKey("notes.id"))
    summary: Mapped[str]
    questions: Mapped[list[dict]] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(default=func.now())


Base.metadata.create_all(engine)


@app.get("/health")
def health():
    return {"status": "ok"}


class NoteCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=100)
    content: str = Field(min_length=10)


class NoteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str


class StudyRecordOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    note_id: int
    summary: str
    questions: list[gsm.QuizQuestion]
    created_at: datetime


def get_db():
    with sessionLocal() as db:
        yield db


db_get = Depends(get_db)


def check_key(x_api_key: str | None = Header(default=None)):
    key = os.getenv("APP_API_KEY")
    if not key or x_api_key != key:
        raise HTTPException(status_code=401, detail="Invalid API Key")


@app.post("/notes", status_code=201, response_model=NoteOut)
def create_note(note: NoteCreate, db: Session = db_get):
    new_note = Note(title=note.title, content=note.content)
    db.add(new_note)
    db.commit()
    db.refresh(new_note)
    return new_note


@app.get("/notes", status_code=200, response_model=list[NoteOut])
def list_notes(search: str | None = None, db: Session = db_get):
    stmt = select(Note)
    if search:
        stmt = stmt.where(
            Note.title.ilike(f"%{search}%") | Note.content.ilike(f"%{search}%")
        )
    return db.scalars(statement=stmt).all()


@app.get("/notes/{note_id}", status_code=200, response_model=NoteOut)
def get_note(note_id: int, db: Session = db_get):
    find_id = db.get(Note, note_id)
    if find_id:
        return find_id
    raise HTTPException(status_code=404, detail="Note does not exist")


@app.post(
    "/notes/{note_id}/study",
    response_model=gsm.StudyMaterial,
    dependencies=[Depends(check_key)],
)
def generate_study_material(note_id: int, db: Session = db_get):

    note = db.get(Note, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note does not exist")
    print("found note, calling Gemini")

    try:
        study_material = gsm.generate_study_material(note.content)
    except (errors.APIError, httpx.TimeoutException):
        raise HTTPException(
            status_code=503, detail="AI Service unavailable. Try again later. "
        )
    except ValidationError as e:
        print("Bad AI response:", e)
        raise HTTPException(status_code=502, detail="Bad AI response. Try again later.")

    print("Gemini Replied")
    if not study_material.is_study_material:
        raise HTTPException(
            status_code=422,
            detail="Insufficient information to generate study material.",
        )
    record = StudyRecord(
        note_id=note.id,
        summary=study_material.summary,
        questions=[q.model_dump() for q in study_material.questions],
    )
    db.add(record)
    db.commit()
    return study_material


@app.get("/notes/{note_id}/study", response_model=list[StudyRecordOut])
def list_study_records(note_id: int, db: Session = db_get):
    if not db.get(Note, note_id):
        raise HTTPException(status_code=404, detail="Note does not exist")

    stmt = select(StudyRecord).where(StudyRecord.note_id == note_id)
    return db.scalars(stmt).all()
