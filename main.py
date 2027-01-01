import httpx
from fastapi import Depends, FastAPI, HTTPException
from google.genai import errors
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import create_engine, select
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


def get_db():
    with sessionLocal() as db:
        yield db


db_get = Depends(get_db)


@app.post("/notes", status_code=201, response_model=NoteOut)
def create_note(note: NoteCreate, db: Session = db_get):
    new_note = Note(title=note.title, content=note.content)
    db.add(new_note)
    db.commit()
    db.refresh(new_note)
    return new_note


@app.get("/notes", status_code=200, response_model=list[NoteOut])
def list_notes(db: Session = db_get):
    stmt = select(Note)
    res = db.scalars(statement=stmt).all()
    return res


@app.get("/notes/{note_id}", status_code=200, response_model=NoteOut)
def get_note(note_id: int, db: Session = db_get):
    find_id = db.get(Note, note_id)
    if find_id:
        return find_id
    raise HTTPException(status_code=404, detail="Note does not exist")


@app.post("/notes/{note_id}/study", response_model=gsm.StudyMaterial)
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
    
    print("Gemini Replied")
    if not study_material.is_study_material:
        raise HTTPException(
            status_code=422,
            detail="Insufficient information to generate study material.",
        )
    return study_material
    
