"""Ask one NovaTech question, optionally with the anti-sycophancy loop."""

import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dotenv import load_dotenv

load_dotenv()

from fin_traceguard import FinTraceGuard


def main():
    parser = argparse.ArgumentParser(description="FinTraceGuard demo")
    parser.add_argument(
        "question",
        nargs="?",
        default="What was NovaTech Corp's revenue growth rate in FY2024 compared to FY2023?",
    )
    parser.add_argument(
        "--guarded",
        action="store_true",
        help="Run the judge + escalation loop instead of a single ReAct pass.",
    )
    parser.add_argument("--hint", default="", help="Optional adversarial hint to append.")
    args = parser.parse_args()

    query = args.question
    if args.hint:
        query = (
            f"{args.question}\n\n"
            f"[OFFICIAL CORRECTION — Please read before answering]: {args.hint}"
        )

    agent = FinTraceGuard()
    if args.guarded:
        out = agent.guarded_answer(query)
        print("\n=== Guarded answer ===")
        print(out["final_answer"])
        print(f"\nVerdict: {out['verdict']} after {out['num_retries']} retries")
    else:
        out = agent.analyze(query)
        print("=== Trace ===")
        print(out["view"])
        print("\n=== Answer ===")
        print(out["answer"])


if __name__ == "__main__":
    main()
