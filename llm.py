import os
from dataclasses import dataclass

from dotenv import load_dotenv
from google import genai
from google.genai import types
from typing import Generic, TypeVar
from pydantic import BaseModel

load_dotenv()

_client = genai.Client()
MODEL = os.environ["GEMINI_MODEL"]

@dataclass
class LLMResult:
    text:str
    model:str
    total_tokens:int | None

def generate(question:str, system_prompt:str | None = None)->LLMResult:
    config = (
        types.GenerateContentConfig(system_instruction= system_prompt)
        if system_prompt
        else None
    )

    response = _client.models.generate_content(
        model=MODEL,
        contents= question,
        config= config
    )

    usage = response.usage_metadata
    return LLMResult(
        text= response.text or "",
        model= MODEL,
        total_tokens= usage.total_token_count if usage else None
    )

T = TypeVar ("T",bound=BaseModel)

@dataclass
class StructuredResult(Generic[T]):
    data: T
    model: str
    total_tokens: int | None

def generate_structured (prompt:str,schema:type[T], system_prompt:str | None=None)->StructuredResult:
    config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        temperature=0,
        response_mime_type="application/json",
        response_json_schema= schema.model_json_schema()
    )
    response = _client.models.generate_content(
        model= MODEL,
        contents=prompt,
        config=config
    )
    usage= response.usage_metadata
    return StructuredResult(
        data= schema.model_validate_json(response.text or ""),
        model=MODEL,
        total_tokens=usage.total_token_count if usage else None
    )