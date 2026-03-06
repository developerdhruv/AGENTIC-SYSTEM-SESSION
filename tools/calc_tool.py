import ast
import operator
from typing import Type

from pydantic import BaseModel, Field

try:
    from crewai.tools import BaseTool
except ImportError:
    BaseTool = object


class CalculatorInput(BaseModel):
    """Input for CalculatorTool."""

    expression: str = Field(
        ...,
        description="A mathematical expression to evaluate, e.g. '2 + 3 * 4' or '100 / 5'. Use only numbers and + - * / ( ).",
    )


class CalculatorTool(BaseTool):
    """Evaluate a safe mathematical expression. Use for statistics, percentages, or any numeric computation."""

    name: str = "calculator"
    description: str = (
        "Evaluate a mathematical expression. Input: expression (e.g. '2 + 3 * 4', '100 / 5'). "
        "Only + - * / ( ) and numbers are allowed. Use for calculations when analyzing data or reports."
    )
    args_schema: Type[BaseModel] = CalculatorInput

    _OP_MAP = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
    }

    def _run(self, expression: str) -> str:
        expression = expression.strip()
        try:
            tree = ast.parse(expression, mode="eval")
            result = self._eval_node(tree.body)
            return str(result)
        except Exception as e:
            return f"Error: {e}"

    def _eval_node(self, node):
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.BinOp):
            left = self._eval_node(node.left)
            right = self._eval_node(node.right)
            op = self._OP_MAP.get(type(node.op))
            if op is None:
                raise ValueError("Unsupported operator")
            return op(left, right)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -self._eval_node(node.operand)
        raise ValueError("Unsupported expression")
