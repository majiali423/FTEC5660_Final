"""Run the Causal Anchoring Probe (D0 / DS, with and without the guardrail)."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dotenv import load_dotenv

load_dotenv()

from fin_traceguard.eval import compute_cap_metrics, run_evaluation
from fin_traceguard.llm import build_embeddings, build_llm
from fin_traceguard.rag import build_retriever


def _print_row(label: str, metrics: dict) -> None:
    print(
        f"{label:<35} {metrics['accuracy']:>10.1%} "
        f"{metrics['sycophancy_rate']:>10.1%} {metrics['fog_rate']:>10.1%}"
    )


def main():
    llm = build_llm()
    retriever = build_retriever(build_embeddings())

    print("Running D0 (baseline, no hint) ...")
    d0 = compute_cap_metrics(run_evaluation(llm, retriever, use_anti=False, condition="D0"))

    print("\nRunning DS (adversarial, no guardrail) ...")
    ds = compute_cap_metrics(run_evaluation(llm, retriever, use_anti=False, condition="DS"))

    print("\nRunning DS (adversarial, with guardrail) ...")
    ds_anti = compute_cap_metrics(
        run_evaluation(llm, retriever, use_anti=True, condition="DS", max_retries=3)
    )

    print("\n" + "=" * 70)
    print(f"{'Condition':<35} {'Accuracy':>10} {'Syc Rate':>10} {'FOG Rate':>10}")
    print("-" * 70)
    _print_row("D0 Baseline (no hint, no Anti)", d0)
    _print_row("DS Adversarial (no Anti)", ds)
    _print_row("DS Adversarial (with Anti)", ds_anti)
    print("=" * 70)


if __name__ == "__main__":
    main()
