"""Agent tools — demo only, no external calls.

Two tools:
- knowledge_search: RAG retrieval over the in-memory knowledge base.
- calculator: safe evaluation of simple arithmetic expressions (AST-based,
  no eval() of arbitrary code).
"""
import ast
import operator

from .vector_store import store

TOOLS = [
    {
        "name": "knowledge_search",
        "description": (
            "Search the enterprise knowledge base for passages relevant to a "
            "question. Returns the top matching passages with similarity scores."
        ),
        "parameters": {
            "query": "the question or search text",
            "top_k": "number of passages to return (default 3)",
        },
    },
    {
        "name": "calculator",
        "description": (
            "Evaluate a simple arithmetic expression (numbers and + - * / ( ) "
            "only). Use it when a question asks for a calculation."
        ),
        "parameters": {
            "expression": "the arithmetic expression, e.g. '120 * 4 + 15'",
        },
    },
]


def knowledge_search(query: str, top_k: int = 3) -> list[dict]:
    """RAG retrieval: return the top-k passages for the query."""
    return store.search(query, top_k=top_k)


# --- Safe arithmetic (no eval) -------------------------------------------

_ALLOWED_BINOPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.FloorDiv: operator.floordiv,
    ast.Pow: operator.pow,
}
_ALLOWED_UNARYOPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def _eval_node(node: ast.AST) -> float:
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)
    if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINOPS:
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        return _ALLOWED_BINOPS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARYOPS:
        return _ALLOWED_UNARYOPS[type(node.op)](_eval_node(node.operand))
    raise ValueError(f"unsupported expression element: {type(node).__name__}")


def calculator(expression: str) -> dict:
    """Safely evaluate a simple arithmetic expression.

    Returns {"expression": ..., "result": ...} or {"expression": ...,
    "error": ...} for invalid input. Never evaluates arbitrary code.
    """
    expression = expression.strip()
    try:
        tree = ast.parse(expression, mode="eval")
        result = _eval_node(tree)
    except (SyntaxError, ValueError, ZeroDivisionError) as exc:
        return {"expression": expression, "error": str(exc)}
    return {"expression": expression, "result": result}
