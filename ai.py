import os

from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def summarize_notes(content: str) -> str:
    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=f"{content}",
    )
    return response.text


print(summarize_notes("Explain what is genai"))




