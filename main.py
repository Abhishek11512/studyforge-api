from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI()
notes = []


@app.get("/health")
def health():
    return {"status": "ok"}


class NoteCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=100)
    content: str = Field(min_length=10)


@app.post("/notes", status_code=201)
def create_note(note: NoteCreate) -> dict:
    new_note = {"title": note.title, "id": len(notes) + 1, "content": note.content}
    notes.append(new_note)
    return new_note


@app.get("/notes")
def list_notes():
    return notes


@app.get("/notes/{note_id}")
def get_note(note_id: int) -> dict:
    for n in notes:
        if n["id"] == note_id:
            return n
    raise HTTPException(status_code=404, detail="Note does not exist")
