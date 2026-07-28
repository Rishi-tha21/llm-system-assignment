from __future__ import annotations

from typing import List, Tuple

import tiktoken


def compress_context(chunks: List[str], max_chunks: int = 4) -> List[str]:
    """Select the most relevant chunks and drop duplicates to minimize token usage."""
    if not chunks:
        return []
    deduped = []
    seen = set()
    for chunk in chunks:
        if chunk not in seen:
            seen.add(chunk)
            deduped.append(chunk)
    return deduped[:max_chunks]


def build_optimized_prompt(task: str, chunks: List[str]) -> Tuple[str, int]:
    """Build a compact prompt using a summary + selected relevant context."""
    selected = compress_context(chunks, max_chunks=4)
    summary = (
        "Summary: Focus on SLA commitments, refund rules, escalation thresholds, and risk notes. "
        "Use only the most relevant policy details."
    )
    context = "\n\n".join(selected)
    prompt = (
        f"You are a concise enterprise support assistant.\n"
        f"Task: {task}\n"
        f"Instructions: answer using the summary and the most relevant context below.\n"
        f"Summary: {summary}\n"
        f"Relevant context:\n{context}\n"
        f"Answer concisely and avoid repeating the full policy text."
    )
    encoding = tiktoken.get_encoding("cl100k_base")
    token_count = len(encoding.encode(prompt))
    return prompt, token_count


def estimate_latency_improvement(baseline_tokens: int, optimized_tokens: int) -> float:
    """Estimate latency improvement by assuming inference is roughly linear with tokens."""
    if baseline_tokens <= 0:
        return 0.0
    ratio = optimized_tokens / baseline_tokens
    return round((1 - ratio) * 100, 2)


def estimate_cost_reduction(baseline_tokens: int, optimized_tokens: int) -> float:
    """Estimate a simple cost reduction ratio."""
    if baseline_tokens <= 0:
        return 0.0
    ratio = optimized_tokens / baseline_tokens
    return round((1 - ratio) * 100, 2)
