import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module(module_name: str, relative_path: str):
    path = ROOT / relative_path
    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_part1_optimization_reduces_tokens():
    optimized = load_module("optimized_part1", "part1-token-optimization/optimized.py")
    baseline = load_module("baseline_part1", "part1-token-optimization/baseline.py")

    prompt, token_count = baseline.build_baseline_prompt("customer support")
    optimized_prompt, optimized_count = optimized.build_optimized_prompt(
        "customer support",
        baseline.build_context_chunks(),
    )

    assert token_count > 50000
    assert optimized_count < token_count
    assert optimized_count < token_count * 0.8
    assert "summary" in optimized_prompt.lower() or "relevant" in optimized_prompt.lower()


def test_debugging_pipeline_returns_final_answer():
    pipeline = load_module("debug_pipeline", "part2-debugging/pipeline.py")
    result = pipeline.run_pipeline("Summarize the launch plan", failure_mode="timeout")

    assert result["status"] == "completed"
    assert result["final_answer"]
    assert result["request_id"]


def test_ci_assets_exist():
    assert (ROOT / ".github" / "workflows" / "ci.yml").exists()
    assert (ROOT / "Dockerfile").exists()
    assert (ROOT / "requirements.txt").exists()
