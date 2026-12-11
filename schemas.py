from typing import Literal
from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from typing import Literal


class TicketClassification(BaseModel):
    category: Literal["facturacion","acceso_cuenta","tarjetas","transferencias","fraude","prestamos","otro"] = Field(description="Categoria principal del ticket.")
    priority: Literal["baja","media","alta","critica"] = Field(description="Urgencia. Fraude o dinero en riesgo es crítica.")
    summary: str = Field(max_length=200, description="Resumen del problema en una frase.")
    needs_human: bool = Field(description="True si es que requiere que una persona lo atienda.")

class TicketRecordOut(TicketClassification):
    id: int
    created_at: datetime
    ticket_text: str
    llm_model: str
    total_tokens: int | None
    latency_ms: int

    model_config= ConfigDict(from_attributes=True)