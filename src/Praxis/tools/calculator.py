from __future__ import annotations
import ast
import operator
from typing import Any
from praxis.tools.base import Tool, ToolResult

_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}
def _self_eval(node:ast.AST)->float:
    if isinstance(node,ast.Constant):
        if isinstance(node.value,(int,float)):
            return node.value
        raise ValueError(f"Unsupported constant type: {type(node.value).__name__}")
    if isinstance(node,ast.BinOp):
        op_type =type(node.op)
        if op_type not in _OPERATORS:
            raise ValueError(f"Unsupported binary operator: {op_type.__name__}")
        return _OPERATORS[op_type](_self_eval(node.left),_self_eval(node.right))
    if isinstance(node,ast.UnaryOp):
        op_type = type(node.op)
        if op_type not in _OPERATORS:
            raise ValueError(f"Unsupported unary operator: {op_type.__name__}")
        return _OPERATORS[op_type](_self_eval(node.operand))
    raise ValueError(f"Unsupported expression: {type(node).__name__}")
class CalculatorTool(Tool):
    name = "calculator"
    description = (
        "Evaluate an arithmetic expression. Supports +, -, *, /, ** (power), "
        "% (modulo), and parentheses. Example: '(100 - 20) * 0.15'"
    )
    def parameters_schema(self) -> dict[str, Any]:
        return{
            "type":"object",
            "properties":{
                "expression": {
                    "type": "string",
                    "description": "The arithmetic expression to evaluate.",
                }           
                  },
            "required": ["expression"],
            "additionalProperties": False,
    
        }
    def execute(self,*,expression:str)->ToolResult:
        try:
            tree = ast.parse(expression, mode="eval")
            result = _self_eval(tree.body)
            return ToolResult(
                success=True,
                output=str(result),
                raw_data={"expression": expression, "result": result},
            )
        except Exception as e:
            return ToolResult(
                success=False,
                output="",
                error=f"{type(e).__name__}: {e}",
            )
        