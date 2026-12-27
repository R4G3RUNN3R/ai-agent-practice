"""Small arithmetic fixture for an isolated tool-calling experiment."""
from operator import add, sub, mul, truediv

class Calculator:
    def __init__(self):
        self.precedence = {"+": 1, "-": 1, "*": 2, "/": 2}
        self.operations = {"+": add, "-": sub, "*": mul, "/": truediv}

    def evaluate(self, source):
        tokens = source.split()
        if not tokens:
            return None
        position = 0

        def expression(minimum_priority):
            nonlocal position
            if position == len(tokens):
                raise ValueError("expected number")
            left = float(tokens[position])
            position += 1
            while position < len(tokens):
                operation = tokens[position]
                if operation not in self.precedence:
                    raise ValueError("expected arithmetic operator")
                priority = self.precedence[operation]
                if priority < minimum_priority:
                    break
                position += 1
                right = expression(priority + 1)
                left = self.operations[operation](left, right)
            return left

        value = expression(0)
        if position != len(tokens):
            raise ValueError("incomplete expression")
        return value
