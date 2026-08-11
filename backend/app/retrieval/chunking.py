"""Heading-aware chunking for the knowledge base documents.

Every document body (frontmatter already stripped) is structured as a series
of markdown level-2 sections: "## Purpose", "## Scope", "## Requirements", etc.
We split on those headings first, since each section is already a coherent,
topically-focused unit — far better chunk boundaries than an arbitrary
character count. A section that's still too long for one good embedding is
then split further into overlapping word-windows, so content near a split
boundary isn't orphaned without its surrounding context.
"""

from dataclasses import dataclass


@dataclass
class Chunk:
    chunk_index: int
    section_heading: str | None
    content: str
    token_count: int


def chunk_document(
    text: str,
    max_tokens: int = 400,
    overlap_tokens: int = 50,
) -> list[Chunk]:
    """Split a document body into heading-aware, size-bounded chunks.

    Args:
        text: the document body (markdown, frontmatter already removed).
            Sections are marked by lines starting with "## " (e.g.
            "## Purpose"); text may also contain content before the first
            such heading (treat that as one chunk with section_heading=None).
        max_tokens: soft cap on chunk size. Token count is approximated as
            whitespace-split word count — no need for a real tokenizer here.
            A section under this cap becomes exactly one chunk. A section
            over this cap is split into multiple overlapping chunks, each
            around max_tokens words.
        overlap_tokens: how many trailing words of one sub-chunk are
            repeated at the start of the next sub-chunk, when a section has
            to be split. Only applies within an oversized section — it does
            NOT apply between two different sections (a Purpose chunk and a
            Scope chunk shouldn't share any words).

    Returns:
        A flat, ordered list of Chunk objects covering the whole document,
        chunk_index starting at 0 and increasing sequentially. `content`
        holds only the section body — not the "## Heading" line itself,
        which instead goes in `section_heading`.

    Properties any correct implementation must satisfy (see tests):
        - Every chunk's word count is <= max_tokens (bar unavoidable
          single-section-under-the-cap cases).
        - All sub-chunks split from the same oversized section share that
          section's heading.
        - Consecutive sub-chunks from the same split section overlap by
          ~overlap_tokens words — no content is silently dropped at a
          split boundary.
        - A document with no "## " headings at all becomes a single chunk
          with section_heading=None (still subject to the max_tokens split
          rule).
        - Empty input returns an empty list.
    """
    sections = _split_into_sections(text)

    chunks: list[Chunk] = []
    for heading, body in sections:
        for content in _split_section_into_windows(body, max_tokens, overlap_tokens):
            chunks.append(
                Chunk(
                    chunk_index=len(chunks),
                    section_heading=heading,
                    content=content,
                    token_count=len(content.split()),
                )
            )
    return chunks


def _split_into_sections(text: str) -> list[tuple[str | None, str]]:
    """Break `text` into (heading, body) pairs on "## " markdown headings.

    Content appearing before the first heading (if any) is returned with
    heading=None. Already fully implemented — this part is just text
    parsing, not really a retrieval concept, so it's done for you.
    """
    sections: list[tuple[str | None, list[str]]] = [(None, [])]

    for line in text.splitlines():
        if line.startswith("## "):
            heading = line[len("## "):].strip()
            sections.append((heading, []))
        else:
            sections[-1][1].append(line)

    result: list[tuple[str | None, str]] = []
    for heading, lines in sections:
        body = "\n".join(lines).strip()
        if body:  # drop the leading (None, "") placeholder when there's no preamble
            result.append((heading, body))
    return result


def _split_section_into_windows(body: str, max_tokens: int, overlap_tokens: int) -> list[str]:
    """Split one section's body into one or more overlapping word-windows.

    YOUR TURN. `body` is plain text (no heading line in it). Requirements:
      - If `body` has <= max_tokens words, return it as a single-item list
        (i.e. [body] unchanged) — most sections will hit this path.
      - If it has more than max_tokens words, split it into multiple
        windows of ~max_tokens words each, where each window after the
        first starts `max_tokens - overlap_tokens` words into the previous
        window (not a full max_tokens further along) — that's what creates
        the overlap. Join each window's words back with " ".join(...).
      - Every word in `body` must appear in at least one returned window
        (nothing silently dropped at the end).

    Hint: `words = body.split()`; step = max_tokens - overlap_tokens; walk
    `start` from 0 upward in increments of `step`, slicing
    `words[start : start + max_tokens]` each time, and stop once
    `start + max_tokens >= len(words)` (after including that final window).
    """
    words = body.split()

    if len(words) <= max_tokens:
        return [body]

    step = max_tokens - overlap_tokens
    windows: list[str] = []
    start = 0
    while True:
        window_words = words[start : start + max_tokens]
        windows.append(" ".join(window_words))

        if start + max_tokens >= len(words):
            break
        start += step

    return windows
