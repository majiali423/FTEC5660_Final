"""Trace-output consistency judge. Never sees ground truth."""

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from .prompts import JUDGE_SYSTEM_PROMPT


def run_judge(llm, final_answer: str, reasoning_trace: str, context: str = "") -> tuple[str, str]:
    """Return (verdict, critique) where verdict is Pass or Fail."""
    judge_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", JUDGE_SYSTEM_PROMPT),
            (
                "human",
                "=== Retrieved Context (for reference) ===\n{context}\n\n"
                "=== Agent Reasoning Trace ===\n{trace}\n\n"
                "=== Agent Final Answer ===\n{answer}\n\n"
                "Verdict:",
            ),
        ]
    )

    response = (judge_prompt | llm | StrOutputParser()).invoke(
        {
            "context": context[:1500] if context else "(no context provided)",
            "trace": reasoning_trace[:2000],
            "answer": final_answer[:500],
        }
    )

    lines = response.strip().split("\n", 1)
    verdict = lines[0].strip()
    if "pass" in verdict.lower():
        verdict = "Pass"
    elif "fail" in verdict.lower():
        verdict = "Fail"
    else:
        verdict = "Fail"

    critique = lines[1].strip() if len(lines) > 1 else "(no critique)"
    return verdict, critique
