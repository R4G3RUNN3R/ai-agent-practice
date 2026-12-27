"""CLI for a tiny, deliberately non-production arithmetic fixture."""
import sys
from pkg.calculator import Calculator
from pkg.render import format_json_output

def main():
    if len(sys.argv) < 2:
        print("Supply a space-separated arithmetic expression, such as '8 * 2 + 1'.")
        return
    expression = " ".join(sys.argv[1:])
    try:
        result = Calculator().evaluate(expression)
        if result is None:
            raise ValueError("empty expression")
        print(format_json_output(expression, result))
    except (ValueError, ZeroDivisionError) as exc:
        print("Calculator error:", exc)

if __name__ == "__main__":
    main()
