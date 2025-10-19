# calc_logic.py
"""
Safe expression evaluator for the calculator (server-side).
Supports: +, -, *, /, %, **, parentheses, unary +/-
Raises EvalError for invalid expressions.
"""

import ast
import operator as op

_ALLOWED_OPERATORS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.Mod: op.mod,
    ast.Pow: op.pow,
    ast.USub: op.neg,
    ast.UAdd: op.pos,
}

class EvalError(Exception):
    pass

def _eval_node(node):
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    if isinstance(node, ast.BinOp):
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        op_type = type(node.op)
        if op_type in _ALLOWED_OPERATORS:
            return _ALLOWED_OPERATORS[op_type](left, right)
        raise EvalError(f"Operator {op_type.__name__} not allowed")
    if isinstance(node, ast.UnaryOp):
        operand = _eval_node(node.operand)
        op_type = type(node.op)
        if op_type in _ALLOWED_OPERATORS:
            return _ALLOWED_OPERATORS[op_type](operand)
        raise EvalError(f"Unary operator {op_type.__name__} not allowed")
    if isinstance(node, ast.Constant):  # Python 3.8+
        if isinstance(node.value, (int, float)):
            return node.value
        raise EvalError("Only numbers are allowed")
    if isinstance(node, ast.Num):  # older python
        return node.n
    # disallow everything else (names, calls, attributes...)
    raise EvalError(f"Unsupported expression: {type(node).__name__}")

def evaluate(expr: str):
    if not expr or expr.strip() == "":
        raise EvalError("Empty expression")
    try:
        parsed = ast.parse(expr, mode="eval")
        return _eval_node(parsed)
    except (SyntaxError, ValueError) as e:
        raise EvalError("Malformed expression") from e
