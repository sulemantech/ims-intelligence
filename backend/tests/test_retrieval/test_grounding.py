import datetime as dt

from app.retrieval.grounding import SYSTEM_PROMPT, build_grounded_messages
from app.retrieval.pipeline import RetrievedChunk


def _chunk(document_code: str, title: str, section_heading: str, content: str) -> RetrievedChunk:
    return RetrievedChunk(
        chunk_id=1,
        document_code=document_code,
        title=title,
        section_heading=section_heading,
        version="1.0",
        effective_date=dt.date(2025, 1, 1),
        content=content,
        score=1.0,
    )


def test_returns_exactly_system_then_user_message():
    messages = build_grounded_messages("What is required?", [])
    assert len(messages) == 2
    assert messages[0]["role"] == "system"
    assert messages[1]["role"] == "user"


def test_system_message_is_the_fixed_grounding_prompt():
    messages = build_grounded_messages("q", [])
    assert messages[0]["content"] == SYSTEM_PROMPT


def test_user_message_contains_the_question():
    messages = build_grounded_messages("What is required before working at heights?", [])
    assert "What is required before working at heights?" in messages[1]["content"]


def test_user_message_with_no_evidence_says_none_found():
    messages = build_grounded_messages("q", [])
    assert "none found" in messages[1]["content"].lower()


def test_user_message_includes_evidence_content_and_citation_metadata():
    evidence = [
        _chunk("WI-002", "Working at Heights Work Instruction", "Requirements", "Fall prevention controls must be used."),
    ]
    messages = build_grounded_messages("What is required?", evidence)
    user_content = messages[1]["content"]

    assert "WI-002" in user_content
    assert "Working at Heights Work Instruction" in user_content
    assert "Requirements" in user_content
    assert "Fall prevention controls must be used." in user_content


def test_evidence_is_numbered_sequentially_starting_at_one():
    evidence = [
        _chunk("A-001", "Doc A", "Purpose", "Content A"),
        _chunk("B-002", "Doc B", "Scope", "Content B"),
        _chunk("C-003", "Doc C", "Records", "Content C"),
    ]
    messages = build_grounded_messages("q", evidence)
    user_content = messages[1]["content"]

    assert "[1]" in user_content
    assert "[2]" in user_content
    assert "[3]" in user_content
    # [1] should come before [2], which should come before [3]
    assert user_content.index("[1]") < user_content.index("[2]") < user_content.index("[3]")


def test_each_evidence_chunk_appears_in_output():
    evidence = [
        _chunk("A-001", "Doc A", "Purpose", "Unique content marker AAA"),
        _chunk("B-002", "Doc B", "Scope", "Unique content marker BBB"),
    ]
    messages = build_grounded_messages("q", evidence)
    user_content = messages[1]["content"]

    assert "Unique content marker AAA" in user_content
    assert "Unique content marker BBB" in user_content
