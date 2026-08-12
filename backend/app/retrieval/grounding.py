"""Builds the LLM chat messages that ground an answer in retrieved evidence
rather than the model's own training-data knowledge, with numbered
citations the model is instructed to reference.
"""

from app.retrieval.pipeline import RetrievedChunk

SYSTEM_PROMPT = (
    "You are a compliance assistant for SouthernBuild Pty Ltd. Answer the "
    "user's question using ONLY the evidence provided below — do not use "
    "any outside knowledge about ISO standards or compliance practices. "
    "When you use a piece of evidence, cite it by its bracket number, e.g. "
    "[1]. If the evidence does not contain enough information to answer "
    "the question, say so clearly instead of guessing."
)


def build_grounded_messages(question: str, evidence: list[RetrievedChunk]) -> list[dict[str, str]]:
    """Build the [system, user] chat messages for a grounded RAG answer.

    Args:
        question: the user's question, verbatim.
        evidence: the chunks retrieve() returned for this question, already
            ranked best-first. May be empty (no relevant evidence found).

    Returns:
        A 2-element list: [{"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": <question + formatted evidence>}] —
        ready to pass straight into chat_completion().

    The user message should look like this (for 2 evidence chunks):

        Question: What is required before working at heights?

        Evidence:
        [1] Working at Heights Work Instruction (WI-002), section: Requirements
        1. A task-specific risk assessment must be completed...

        [2] Working at Heights Work Instruction (WI-002), section: Scope
        Applies to any work performed at a height of 2 metres or more...

    Steps:
      1. Start building the user message with "Question: {question}\\n\\n".
      2. If `evidence` is empty, append something like "Evidence: none found."
         instead of an evidence list — the model still needs SOME evidence
         section so it has a clear signal that nothing was found, and can
         apply the system prompt's "say so instead of guessing" instruction.
      3. Otherwise append "Evidence:\\n", then for each chunk (1-indexed via
         `enumerate(evidence, start=1)`), append a block:
         "[{i}] {chunk.title} ({chunk.document_code}), section: {chunk.section_heading}\\n{chunk.content}\\n\\n"
      4. Return [{"role": "system", "content": SYSTEM_PROMPT},
                 {"role": "user", "content": <the string you built>}].
    """
    user_message = f"Question: {question}\n\n"
    if not evidence:
        user_message += "Evidence: none found."
    else:
        user_message += "Evidence:\n"
        for i, chunk in enumerate(evidence, start=1):
            user_message += f"[{i}] {chunk.title} ({chunk.document_code}), section: {chunk.section_heading}\n{chunk.content}\n\n"
    return [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user_message}]
