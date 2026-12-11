import os
from collections.abc import Iterator
from datetime import datetime

from dotenv import load_dotenv
from sqlalchemy import DateTime, String, Text, create_engine, func
from sqlalchemy.engine import URL
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    Session,
    mapped_column,
    sessionmaker
)

load_dotenv()

def _build_url()->URL:
    query={
        "driver": os.environ.get("DB_DRIVER","ODBC Driver 18 for SQL Server"),
        "TrustServerCertificate":"yes" #Por el momento sera así para el desarrollo local
    }
    query["Trusted_Connection"]="yes"
    return URL.create(
        "mssql+pyodbc",
        host=os.environ["DB_SERVER"],
        database=os.environ["DB_NAME"],
        query=query
    )

engine = create_engine(_build_url(),pool_pre_ping=True)
SessionLocal= sessionmaker(bind=engine, autoflush=False)

class Base(DeclarativeBase):
    pass

class TicketRecord(Base):
    __tablename__="ticket_classifications"

    id:Mapped[int]= mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.sysutcdatetime()
    )
    ticket_text: Mapped[str] = mapped_column(Text)
    category: Mapped[str]= mapped_column(String(30))
    priority: Mapped[str]=mapped_column(String(10))
    summary: Mapped[str]= mapped_column(String(200))
    needs_human: Mapped[bool]
    llm_model: Mapped[str]= mapped_column(String(50))
    total_tokens: Mapped[int | None]
    latency_ms:Mapped[int]

def get_db()->Iterator[Session]:
    db= SessionLocal()
    try:
        yield db
    finally:
        db.close()