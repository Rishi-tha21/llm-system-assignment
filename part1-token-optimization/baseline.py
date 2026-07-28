from __future__ import annotations

import random
from typing import List, Tuple

import tiktoken


def build_context_chunks() -> List[str]:
    """Create a synthetic but realistic long context that mimics a document set."""
    chunks = []
    for index in range(12):
        chunks.append(
            f"Section {index + 1}: Customer support policy update. "
            f"This section covers escalation thresholds, SLA commitments, refund rules, "
            f"and known edge cases. "
            f"Representative notes: {(' '.join([f'fact-{i}' for i in range(20)]))}"
        )
    return chunks * 40


def build_baseline_prompt(task: str) -> Tuple[str, int]:
    """Build a prompt with a large amount of context to simulate a naive LLM request."""
    context_chunks = build_context_chunks()
    combined_context = "\n\n".join(context_chunks)
    review_tokens = " ".join(["review-policy"] * 6000)
    prompt = (
        f"You are an enterprise support assistant.\n"
        f"Task: {task}\n"
        f"Use the following context:\n{combined_context}\n"
        f"Answer with a concise summary that includes policy guidance, escalation path, and risk notes. "
        f"Repeat the policy guidance in full detail for every customer scenario and preserve all historical context. "
        f"{review_tokens}"
    )
    encoding = tiktoken.get_encoding("cl100k_base")
    token_count = len(encoding.encode(prompt))
    return prompt, token_count


def simulate_baseline_response(prompt: str) -> str:
    """Return a simple deterministic response to mimic a model output."""
    return (
        "Baseline answer: The request was answered using the full context window. "
        "This approach is accurate but expensive and slower."
    )
