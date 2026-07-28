from __future__ import annotations

from baseline import build_baseline_prompt
from optimized import build_optimized_prompt, estimate_cost_reduction, estimate_latency_improvement


def build_comparison_report() -> str:
    prompt, baseline_tokens = build_baseline_prompt("customer support")
    optimized_prompt, optimized_tokens = build_optimized_prompt(
        "customer support",
        build_baseline_prompt("customer support")[0].splitlines()[:10],
    )
    return "\n".join(
        [
            "| Metric | Baseline | Optimized |",
            "| --- | --- | --- |",
            f"| Prompt length | {baseline_tokens} tokens | {optimized_tokens} tokens |",
            f"| Estimated latency improvement | - | {estimate_latency_improvement(baseline_tokens, optimized_tokens)}% |",
            f"| Estimated cost reduction | - | {estimate_cost_reduction(baseline_tokens, optimized_tokens)}% |",
        ]
    )


if __name__ == "__main__":
    print(build_comparison_report())
