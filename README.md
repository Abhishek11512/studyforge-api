# StudyForge: a REST API that converts your notes into summaries and quizzes.

## What it does

1. It summarises the note given to it and simplifies them.
2. It generates quizzes to study in a question and answer pattern
3. It saves both note and study_material history that can be accessed again.

## Tech stack

1. Python: The main programming language it is built upon.
2. FastAPI: Used for the web frameworks and routing
3. Pydantic: Used to check incoming and outgoing data and validates their proper shape/format.
4. SQLAlchemy: Used to connect python with the database
5. SQLite: The actual database which stores the notes and study materials generated.
6. Google Gemini API: The Model Used for the quiz and summary generation

## Installation

Step 1: Download the code
```
git clone https://github.com/Abhishek11512/studyforge-api.git
cd studyforge-api
```

Step 2: Create and activate a virtual environment

Run the commands below in PowerShell:
```
python -m venv .venv
.venv\Scripts\activate
```

To leave the virtual environment later, run `deactivate`. 

Step 3: Install the dependencies

Run the code below in powershell: 

```
pip install -r requirements.txt
```

Step 4: Create a `.env` file with your own api key

```
GEMINI_API_KEY=your-api-key (No spaces after = and no "")
```

Step 5: Run the FastAPI Server

Run the code below in powershell: 

```
fastapi dev main.py
```

Step 6: Open the route at http://127.0.0.1:8000/docs 

Use: CTRL + C in the FastAPI terminal to stop the server.

## Endpoints

| Method | Path | Function_name | Purpose | 
|--------|------|---------------|---------|
| GET | `/health` | health |Checks whether the server is running |
| POST | `/notes` | create_note |Creates a note with title and content in it |
| GET | `/notes` | list_notes | Get list of all notes from the table if executed without any input in search block else will fetch notes matching the searched keyword |
| GET | `/notes/{note_id}` | get_note | Fetches a created note from the database using its id |
| POST | `/notes/{note_id}/study` | generate_study_material | generates Questions and Quizzes of the note id provided |
| GET | `/notes/{note_id}/study` | list_study_records | Returns all saved quizzes for a note |

## Errors and status_code

| error_code | Reason |
|------------|--------|
| 404 | The note ID doesn't Exist |
| 503 | Occurs due to model unavailability or workload. Please try again after sometime or keep trying till it recovers |
| 500 | Unexpected Server Error |
| 502 | It Arises due to bad AI response or a validation error |
| 422 | Invalid input or notes too thin to generate something |
| 401 | Expected when the APP API KEY is Invalid. 

## Known Limitations

1. It generates only 3 questions and answers.
2. No user accounts so anyone with the access can read all records
3. Questions are majorly recalling the notes and AI answers should always be checked.
4. The data resets on each redeploy due to usage of free plan of render so no real database.

## For Testing purpose

Visit https://studyforge-api-235o.onrender.com/docs#/ to use the application and test. 
APP_API_KEY=ZHSRM9DpJYWLs2PN94j5A8j05QssrUqalUuYw4Bp5mc

## Running tests

```
pip install pytest
python -m pytest -v
```

## Working display

1)<img width="1869" height="991" alt="image" src="https://github.com/user-attachments/assets/aaaf1556-e6f9-494a-9356-e378848238df" />
2)<img width="1869" height="991" alt="image" src="https://github.com/user-attachments/assets/a3ff629e-820f-4bfb-b169-e2d405d0ee8a" />
3)<img width="1869" height="991" alt="image" src="https://github.com/user-attachments/assets/365daf51-ff43-4bc8-9ded-4f71e8b3ade4" />



