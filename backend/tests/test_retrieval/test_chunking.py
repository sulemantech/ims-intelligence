from app.retrieval.chunking import chunk_document


def test_empty_text_returns_no_chunks():
    assert chunk_document("", max_tokens=400, overlap_tokens=50) == []


def test_splits_on_level_two_headings():
    text = (
        "## Purpose\n"
        "This describes why the procedure exists.\n\n"
        "## Scope\n"
        "This describes who the procedure applies to.\n"
    )
    chunks = chunk_document(text, max_tokens=400, overlap_tokens=50)
    assert [c.section_heading for c in chunks] == ["Purpose", "Scope"]
    assert "why the procedure exists" in chunks[0].content
    assert "who the procedure applies to" in chunks[1].content


def test_heading_line_itself_is_not_included_in_content():
    text = "## Purpose\nSome body text.\n"
    chunks = chunk_document(text, max_tokens=400, overlap_tokens=50)
    assert len(chunks) == 1
    assert "## Purpose" not in chunks[0].content
    assert "Purpose" not in chunks[0].content  # heading text itself, not just the marker


def test_chunk_indexes_are_sequential_from_zero():
    text = "## A\nshort\n\n## B\nshort\n\n## C\nshort\n"
    chunks = chunk_document(text, max_tokens=400, overlap_tokens=50)
    assert [c.chunk_index for c in chunks] == [0, 1, 2]


def test_short_section_is_not_split():
    text = "## Purpose\n" + " ".join(["word"] * 20) + "\n"
    chunks = chunk_document(text, max_tokens=400, overlap_tokens=50)
    assert len(chunks) == 1
    assert chunks[0].token_count == 20


def test_text_with_no_headings_becomes_one_chunk_with_no_section():
    text = "Just some plain content with no markdown headings at all."
    chunks = chunk_document(text, max_tokens=400, overlap_tokens=50)
    assert len(chunks) == 1
    assert chunks[0].section_heading is None


def test_oversized_section_is_split_into_multiple_chunks_sharing_heading():
    long_body = " ".join(f"word{i}" for i in range(250))
    text = f"## Requirements\n{long_body}\n"
    chunks = chunk_document(text, max_tokens=100, overlap_tokens=20)

    assert len(chunks) > 1
    assert all(c.section_heading == "Requirements" for c in chunks)
    # every chunk should respect the token budget
    assert all(c.token_count <= 100 for c in chunks)


def test_oversized_section_split_has_overlapping_content_between_consecutive_chunks():
    long_body = " ".join(f"word{i}" for i in range(250))
    text = f"## Requirements\n{long_body}\n"
    chunks = chunk_document(text, max_tokens=100, overlap_tokens=20)

    for first, second in zip(chunks, chunks[1:]):
        first_words = first.content.split()
        second_words = second.content.split()
        # the tail of one chunk and the head of the next should share words
        # (i.e. the split didn't just cut the section into disjoint pieces)
        overlap = set(first_words[-20:]) & set(second_words[:20])
        assert overlap, "expected overlapping words between consecutive split chunks"


def test_oversized_section_split_does_not_drop_any_words():
    words = [f"word{i}" for i in range(250)]
    long_body = " ".join(words)
    text = f"## Requirements\n{long_body}\n"
    chunks = chunk_document(text, max_tokens=100, overlap_tokens=20)

    all_words_seen = set()
    for c in chunks:
        all_words_seen.update(c.content.split())
    assert all_words_seen == set(words)


def test_multiple_sections_where_only_one_is_oversized():
    long_body = " ".join(f"word{i}" for i in range(250))
    text = f"## Purpose\nshort intro\n\n## Requirements\n{long_body}\n\n## Records\nshort outro\n"
    chunks = chunk_document(text, max_tokens=100, overlap_tokens=20)

    headings = [c.section_heading for c in chunks]
    assert headings[0] == "Purpose"
    assert headings[-1] == "Records"
    assert headings.count("Requirements") > 1
