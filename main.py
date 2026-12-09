import logging

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

import llm

logger = logging.getLogger("app")
app = FastAPI(title="AI Engineer journey")

class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)
    system_prompt:str | None= Field(default= None, max_length=500)

class AskResponse(BaseModel):
    answer: str
    model: str
    usedtokens: int | None = None

@app.get("/health")
def health():
    return {"status":"ok"}

@app.post("/ask",response_model=AskResponse)
def ask(body:AskRequest):
    try:
        result= llm.generate(body.question,body.system_prompt)
    except Exception:
        logger.exception("The request to the model failed")
        raise HTTPException(
            status_code=502,
            detail= "Unable to get response from model"
        )
    return AskResponse(
        answer=result.text,
        model=result.model,
        usedtokens= result.total_tokens
    )