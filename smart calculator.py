"""
Smart Calculator
Features: basic math, percentages, square root, and calculation history.
"""

import ast
import math
import operator
import re

# Only these operators are allowed (safe alternative to eval)
OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

NUM = r"(\d+(?:\.\d+)?)"


class Calculator:
    def __init__(self):
        self.history = []

    # ---------- Percentage handling ----------
    @staticmethod
    def _convert_percentages(expr: str) -> str:
        """Turn percentage syntax into plain arithmetic.

        20% of 150   -> (20/100)*150
        200 + 10%    -> 200 + (200*10/100)
        200 - 10%    -> 200 - (200*10/100)
        50%          -> (50/100)
        """
        expr = re.sub(rf"{NUM}\s*%\s*of\s*{NUM}", r"((\1/100)*\2)", expr, flags=re.I)
        expr = re.sub(rf"{NUM}\s*([+-])\s*{NUM}\s*%(?!\s*[\d(])",
                      r"(\1 \2 (\1*\3/100))", expr)
        expr = re.sub(rf"{NUM}\s*%(?!\s*[\d(])", r"(\1/100)", expr)
        return expr

    # ---------- Safe evaluation ----------
    def _eval_node(self, node):
        if isinstance(node, ast.Expression):
            return self._eval_node(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](
                self._eval_node(node.left), self._eval_node(node.right)
            )
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](self._eval_node(node.operand))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in ("sqrt", "root") and len(node.args) == 1:
                value = self._eval_node(node.args[0])
                if value < 0:
                    raise ValueError("Cannot take square root of a negative number")
                return math.sqrt(value)
        raise ValueError("Invalid expression")

    def calculate(self, expression: str):
        expr = expression.strip()
        if not expr:
            raise ValueError("Empty expression")

        # "sqrt 16" -> "sqrt(16)"
        expr = re.sub(r"\b(sqrt|root)\s+(\d+(?:\.\d+)?)", r"sqrt(\2)", expr, flags=re.I)
        expr = re.sub(r"√\s*(\d+(?:\.\d+)?)", r"sqrt(\1)", expr)
        expr = expr.replace("^", "**").replace("x", "*").replace("×", "*").replace("÷", "/")
        expr = self._convert_percentages(expr)

        try:
            tree = ast.parse(expr, mode="eval")
            result = self._eval_node(tree)
        except ZeroDivisionError:
            raise ValueError("Cannot divide by zero")
        except SyntaxError:
            raise ValueError("Invalid expression")

        if isinstance(result, float):
            result = round(result, 10)
            if result.is_integer():
                result = int(result)

        self.history.append((expression.strip(), result))
        return result

    # ---------- History ----------
    def show_history(self):
        if not self.history:
            print("No history yet.")
            return
        print("\n--- History ---")
        for i, (expr, res) in enumerate(self.history, 1):
            print(f"{i}. {expr} = {res}")
        print("---------------")

    def clear_history(self):
        self.history.clear()
        print("History cleared.")

    def last_result(self):
        return self.history[-1][1] if self.history else None


HELP = """
Smart Calculator
  Basic math  :  12 + 5 * 3      (supports + - * / // % ** and parentheses)
  Percentage  :  20% of 150  |  200 + 10%  |  200 - 15%  |  50%
  Square root :  sqrt(81)  |  sqrt 81  |  √81
  Last result :  use 'ans' in an expression (e.g. ans * 2)

Commands: history | clear | help | exit
"""


def main():
    calc = Calculator()
    print(HELP)

    while True:
        try:
            user_input = input(">>> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        command = user_input.lower()
        if command in ("exit", "quit", "q"):
            print("Goodbye!")
            break
        if command == "history":
            calc.show_history()
        elif command == "clear":
            calc.clear_history()
        elif command == "help":
            print(HELP)
        elif command:
            if "ans" in command:
                last = calc.last_result()
                if last is None:
                    print("Error: no previous result to use.")
                    continue
                user_input = re.sub(r"\bans\b", f"({last})", user_input, flags=re.I)
            try:
                print(f"= {calc.calculate(user_input)}")
            except ValueError as e:
                print(f"Error: {e}")


if __name__ == "__main__":
    main()
