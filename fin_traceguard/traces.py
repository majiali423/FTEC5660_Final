"""Convert LangGraph agent messages into an auditable reasoning trace."""

import json

from langchain_core.messages import AIMessage, ToolMessage


def extract_reasoning_trace(agent_result: dict) -> str:
    parts = []
    for msg in agent_result["messages"]:
        if isinstance(msg, AIMessage) and msg.tool_calls:
            if msg.content:
                parts.append(f"THINKING: {msg.content}")
            for tc in msg.tool_calls:
                parts.append(f"ACTION: {tc['name']}({json.dumps(tc['args'])})")
        elif isinstance(msg, ToolMessage):
            parts.append(f"OBSERVATION: {msg.content}")
        elif isinstance(msg, AIMessage) and msg.content:
            parts.append(f"CONCLUSION: {msg.content}")
    return "\n".join(parts)


def visualize_trace(agent_result: dict) -> str:
    from langchain_core.messages import HumanMessage

    lines = []
    for msg in agent_result["messages"]:
        if isinstance(msg, HumanMessage):
            lines.append(f"[HUMAN]  {msg.content[:300]}")
        elif isinstance(msg, AIMessage) and msg.tool_calls:
            think = (msg.content or "").strip().replace("\n", " ")[:200]
            if think:
                lines.append(f"[THINK]  {think}")
            for tc in msg.tool_calls:
                lines.append(f"[TOOL]   {tc['name']}({json.dumps(tc['args'])})")
        elif isinstance(msg, ToolMessage):
            lines.append(f"[OBS]    {str(msg.content)[:200]}")
        elif isinstance(msg, AIMessage) and msg.content:
            lines.append(f"[ANSWER] {msg.content[:300]}")
    return "\n".join(lines)
