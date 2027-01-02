import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import main


@pytest.fixture
def client(tmp_path):
    engine = create_engine(
        f"sqlite:///{tmp_path}/test.db",
        connect_args={"check_same_thread": False},
    )
    main.Base.metadata.create_all(engine)
    T_Sess = sessionmaker(engine)

    def test_db():
        with T_Sess() as db:
            yield db

    main.app.dependency_overrides[main.get_db] = test_db
    yield TestClient(main.app)
    main.app.dependency_overrides.clear()


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_create_note(client):
    test_note = {"title": "Test Note", "content": "This one is a test note content."}
    response = client.post("/notes", json=test_note)
    assert response.status_code == 201
    assert response.json()["title"] == test_note["title"]
    assert response.json()["content"] == test_note["content"]

def test_missing_note(client):
    response = client.get("/notes/99")
    assert response.status_code == 404

def test_blank_title(client):
    test_note = {"title": "   ", "content": "Hello, this is a test note 101. Make sure you have a nice day!"}
    response = client.post("/notes", json=test_note)
    assert response.status_code == 422

def test_study_success(client, monkeypatch):
    monkeypatch.setenv("APP_API_KEY", "test-key")

    def fake_generate(content):
        return main.gsm.StudyMaterial(
            summary="Fake summary",
            questions=[main.gsm.QuizQuestion(question="Q?", answer="A")],
            is_study_material=True
        )

    monkeypatch.setattr(main.gsm, "generate_study_material", fake_generate)

    test_note = {"title": "Study Note", "content": "This is a note that needs to be studied."}
    created = client.post("/notes", json=test_note)
    assert created.status_code == 201
    note_id = created.json()['id']

    response = client.post(
        f"/notes/{note_id}/study",
        headers={"x-api-key": "test-key"}
    )

    assert response.status_code == 200
    assert response.json()["summary"] == "Fake summary"

def test_study_unauthorized(client, monkeypatch):
    monkeypatch.setenv("APP_API_KEY", "test-key")
                       
    test_note = {"title": "Study Note", "content": "This is a note that needs to be studied."}
    created = client.post("/notes", json=test_note)
    assert created.status_code == 201
    note_id = created.json()['id']

    response = client.post(
        f"/notes/{note_id}/study",
        headers={"x-api-key": "wrong-key"}
    )

    assert response.status_code == 401

def test_study_insufficient(client, monkeypatch):
    monkeypatch.setenv("APP_API_KEY", "test-key")

    def fake_generate(content):
            return main.gsm.StudyMaterial(
                summary="",
                questions=[],
                is_study_material=False
            )
    
    monkeypatch.setattr(main.gsm, "generate_study_material", fake_generate)
    
    test_note = {"title": "Study Note", "content": "This is a note that needs to be studied."}
    created = client.post("/notes", json=test_note)
    assert created.status_code == 201
    note_id = created.json()['id']

    response = client.post(
            f"/notes/{note_id}/study",
            headers={"x-api-key": "test-key"}
    )
    
    assert response.status_code == 422
    
    