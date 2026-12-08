import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client()  # toma GEMINI_API_KEY del entorno

response = client.models.generate_content(
    model=os.environ["GEMINI_MODEL"],
    contents="Explícame que es el Jailbreak en PS4",
)
print(response.text)