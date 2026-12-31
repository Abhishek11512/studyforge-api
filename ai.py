import os

from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


class QuizQuestion(BaseModel):
    question: str
    answer: str


class StudyMaterial(BaseModel):
    summary: str
    questions: list[QuizQuestion]


def generate_study_material(content: str) -> StudyMaterial:
    prompt = f"""Summarize the notes below in a few sentences.
Then write exactly 3 quiz questions, each with its answer.
Use only the information in the notes.

Notes:
{content}
"""
    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": StudyMaterial,
        },
    )
    return StudyMaterial.model_validate_json(response.text)

if __name__=="__main__":
    notes = """Coffee beans are actually the seeds found inside the red fruit of the Coffea plant, often called coffee cherries.
After harvesting, farmers use either the washed process, which removes the fruit pulp with water for a brighter flavor, or the natural process, which dries the whole cherry in the sun for a sweeter taste.
Green coffee beans are then roasted at high temperatures, triggering the Maillard reaction that turns them brown and develops their aroma.
Once roasted, coffee gradually loses its freshness as oxygen breaks down its aromatic oils over a few weeks."""


    material = generate_study_material(notes)
    for item in material.questions:
        print("Question:", item.question)
        print("Answer:",item.answer)
    print(material.summary)
    
