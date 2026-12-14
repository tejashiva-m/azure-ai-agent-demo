"""Rule-based agent — demo only, no LLM calls.

Plan: retrieve relevant knowledge base passages first; if the question
contains an arithmetic expression, call the calculator tool too; compose
the final answer from the top passage plus any tool results. Every step
is recorded in a trace so the agent's reasoning is visible.
"""
import re

from .tools import calculator, knowledge_search

# Matches a run of numbers joined by arithmetic operators, e.g. "120 * 4 + 15".
ARITHMETIC_RE = re.compile(
    r"(\d+(?:\.\d+)?(?:\s*[+\-*/]\s*\d+(?:\.\d+)?)+)"
)


def run_agent(question: str, top_k: int = 3) -> dict:
    """Run the agent over one question. Returns steps, answer, sources."""
    steps: list[dict] = []

    steps.append({
        "step": "plan",
        "tool": None,
        "input": question,
        "output": (
            "Retrieve relevant knowledge base passages first. "
            "If the question contains an arithmetic expression, call the "
            "calculator tool as well. Compose the final answer from the "
            "retrieved passages and any tool results."
        ),
    })

    passages = knowledge_search(question, top_k=top_k)
    steps.append({
        "step": "tool_call",
        "tool": "knowledge_search",
        "input": {"query": question, "top_k": top_k},
        "output": [
            {"id": p["id"], "score": p["score"]} for p in passages
        ],
    })

    calc_result = None
    match = ARITHMETIC_RE.search(question)
    if match:
        calc_result = calculator(match.group(1))
        steps.append({
            "step": "tool_call",
            "tool": "calculator",
            "input": {"expression": match.group(1)},
            "output": calc_result,
        })

    if passages:
        answer = passages[0]["text"]
    else:
        answer = "No relevant passage was found in the knowledge base."

    if calc_result and "result" in calc_result:
        answer += (
            f" The calculation {calc_result['expression']} = "
            f"{calc_result['result']}."
        )

    steps.append({
        "step": "compose",
        "tool": None,
        "input": "top passage + tool results",
        "output": answer,
    })

    return {
        "question": question,
        "steps": steps,
        "answer": answer,
        "sources": [p["id"] for p in passages],
    }
