def test_chat_requires_authentication(client):
    response = client.post("/api/chat", json={"question": "What is required before working at heights?"})
    assert response.status_code in (401, 403)


def test_chat_returns_grounded_answer_with_correct_citation(client, auth_headers):
    """End-to-end: real DB, real retrieval pipeline, real (fast) LLM call.
    Uses a question we already know retrieval nails (95% hit-rate@5 in
    eval/retrieval_eval.py) so this test isn't at the mercy of retrieval
    quality — it's specifically checking that the endpoint wiring works.
    """
    response = client.post(
        "/api/chat",
        json={"question": "What is required before working at heights on site?"},
        headers=auth_headers("viewer"),
    )
    assert response.status_code == 200

    payload = response.json()
    assert isinstance(payload["answer"], str)
    assert len(payload["answer"].strip()) > 0

    citation_codes = [c["document_code"] for c in payload["citations"]]
    assert "WI-002" in citation_codes


def test_chat_citation_shape(client, auth_headers):
    response = client.post(
        "/api/chat",
        json={"question": "What is required before working at heights on site?"},
        headers=auth_headers("viewer"),
    )
    citations = response.json()["citations"]
    assert len(citations) > 0
    for citation in citations:
        assert set(citation.keys()) == {"document_code", "title", "section_heading", "version"}
