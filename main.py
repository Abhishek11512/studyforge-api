from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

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
        print("opened")
        yield db
        print("closing")


@app.post("/notes", status_code=201, response_model=NoteOut)
def create_note(note: NoteCreate, db: Session = Depends(get_db)):
    new_note = Note(title=note.title, content=note.content)
    db.add(new_note)
    db.commit()
    db.refresh(new_note)
    return new_note


@app.get("/notes", status_code=200, response_model=list[NoteOut])
def list_notes(db: Session = Depends(get_db)):
    stmt = select(Note)
    res = db.scalars(statement=stmt).all()
    print("route running")
    return res


@app.get("/notes/{note_id}", status_code=200, response_model=NoteOut)
def get_note(note_id: int, db: Session = Depends(get_db)):
    find_id = db.get(Note, note_id)
    if find_id:
        return find_id
    raise HTTPException(status_code=404, detail="Note does not exist")
