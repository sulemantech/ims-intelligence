"""The plain-RAG chat endpoint — retrieve evidence, ground an LLM answer in
it, return the answer with citations. No agent, no tools, no multi-step
reasoning yet (that's Stage 5+); this just proves the retrieve-then-answer
loop works end to end.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.agent.llm import chat_completion
from app.api.deps import get_current_user
from app.db.models.user import User
from app.db.session import get_db
from app.retrieval.grounding import build_grounded_messages
from app.retrieval.pipeline import retrieve
from app.schemas.chat import ChatRequest, ChatResponse, CitationOut

router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(
    payload: ChatRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ChatResponse:
    """Handle one grounded RAG question.

    Steps:
      1. Retrieve evidence: `evidence = retrieve(db, payload.question, k=5)`
         — this is your full hybrid pipeline (pgvector + BM25 + RRF +
         reranking), already built and tested.
      2. Build grounded messages: `messages = build_grounded_messages(payload.question, evidence)`.
      3. Call the LLM: `answer = chat_completion(messages)`.
      4. Build the citations list: one `CitationOut` per evidence chunk,
         e.g. `CitationOut(document_code=e.document_code, title=e.title,
         section_heading=e.section_heading, version=e.version)` for each
         `e` in `evidence`.
      5. Return `ChatResponse(answer=answer, citations=<that list>)`.

    Every piece here (retrieve, build_grounded_messages, chat_completion)
    is already built and tested — this function is pure wiring, four lines.
    """
    evidence = retrieve(db,payload.question, k=5)
    messages = build_grounded_messages(payload.question, evidence)
    answer = chat_completion(messages)
    citations = [CitationOut(
        document_code=e.document_code,
        title=e.title,
        section_heading=e.section_heading,
        version=e.version,
    ) for e in evidence]
    return ChatResponse(answer=answer, citations=citations)
