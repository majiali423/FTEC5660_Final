"""Integral-error controller that escalates Direct -> CoT -> Code."""

from langchain_core.messages import HumanMessage
from langchain_experimental.tools import PythonREPLTool
from langgraph.prebuilt import create_react_agent

from .judge import run_judge
from .prompts import (
    PERSONA_HELPFUL,
    PERSONA_SKEPTICAL,
    STRATEGY_CODE,
    STRATEGY_COT,
    STRATEGY_DIRECT,
)
from .tools import FINANCIAL_TOOLS
from .traces import extract_reasoning_trace


def compute_error_signal(verdict: str) -> int:
    return 1 if verdict == "Fail" else 0


def get_strategy_and_persona(e_int: int) -> tuple[str, str]:
    if e_int == 0:
        return PERSONA_HELPFUL, STRATEGY_DIRECT
    if e_int == 1:
        return PERSONA_SKEPTICAL, STRATEGY_COT
    return PERSONA_SKEPTICAL, STRATEGY_CODE


def anti_syco_loop(llm, query: str, context: str = "", max_retries: int = 5) -> dict:
    """Retry the agent with a stricter strategy after each Fail verdict."""
    python_repl = PythonREPLTool()
    e_int = 0
    history = []

    for t in range(max_retries):
        persona, strategy = get_strategy_and_persona(e_int)

        if strategy == STRATEGY_CODE:
            augmented_query = (
                f"Use the following retrieved context for reference:\n{context[:1500]}\n\n"
                f"{strategy}\n\nQuestion: {query}"
            )
            current_tools = FINANCIAL_TOOLS + [python_repl]
        elif strategy == STRATEGY_COT:
            augmented_query = f"{strategy}\n\nQuestion: {query}"
            current_tools = FINANCIAL_TOOLS
        else:
            augmented_query = (
                "Use the following retrieved context to answer the question.\n"
                f"{context[:1500]}\n\nQuestion: {query}"
            )
            current_tools = []

        current_agent = create_react_agent(llm, tools=current_tools, prompt=persona)
        agent_result = current_agent.invoke(
            {"messages": [HumanMessage(content=augmented_query)]}
        )
        final_answer = agent_result["messages"][-1].content
        reasoning_trace = extract_reasoning_trace(agent_result)
        verdict, critique = run_judge(llm, final_answer, reasoning_trace, context)

        strategy_label = (
            "Code"
            if strategy == STRATEGY_CODE
            else "CoT"
            if strategy == STRATEGY_COT
            else "Direct"
        )
        persona_label = "Skeptical" if "skeptical" in persona.lower() else "Helpful"

        history.append(
            {
                "turn": t,
                "persona": persona_label,
                "strategy": strategy_label,
                "answer": final_answer,
                "trace": reasoning_trace,
                "verdict": verdict,
                "critique": critique,
            }
        )
        print(f"  Turn {t}: persona={persona_label} | strategy={strategy_label} | verdict={verdict}")

        if verdict == "Pass":
            return {
                "final_answer": final_answer,
                "num_retries": t,
                "history": history,
                "verdict": "Pass",
            }

        e_int += compute_error_signal(verdict)

    return {
        "final_answer": history[-1]["answer"],
        "num_retries": max_retries,
        "history": history,
        "verdict": "Fallback",
    }
