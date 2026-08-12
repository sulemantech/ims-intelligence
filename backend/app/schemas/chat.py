from app.schemas.base import ORMModel


class ChatRequest(ORMModel):
    question: str


class CitationOut(ORMModel):
    document_code: str
    title: str
    section_heading: str | None
    version: str


class ChatResponse(ORMModel):
    answer: str
    citations: list[CitationOut]
