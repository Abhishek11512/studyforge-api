import os

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel

load_dotenv()
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"), http_options=types.HttpOptions(timeout=60_000)
)


class QuizQuestion(BaseModel):
    question: str
    answer: str


class StudyMaterial(BaseModel):
    summary: str
    questions: list[QuizQuestion]
    is_study_material: bool


def generate_study_material(content: str) -> StudyMaterial:
    prompt = f"""Summarize the notes below in a few sentences.
Then write exactly 3 quiz questions, each with its answer.
Use only the information in the notes. If the provided notes are not sufficient to create a summary and quiz questions,set the field is_study_material to False and leave the summary and questions fields empty."

Notes:
{content}
"""
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": StudyMaterial,
        },
    )    
    if not response.text:
        return StudyMaterial(summary="", questions=[], is_study_material=False)
    
    return StudyMaterial.model_validate_json(response.text)

#for Test only!!
# if __name__ == "__main__":
#     notes = """abcdef xchsdee qwerty vwxyz""" 

#     material = generate_study_material(notes)
#     for item in material.questions:
#         print("Question:", item.question)
#         print("Answer:", item.answer)
#     print(material.summary)
