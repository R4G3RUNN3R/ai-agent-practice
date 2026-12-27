import ast

def _shape(source: str) -> str:
    tree = ast.parse(source)
    matches = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Assign, ast.AnnAssign)):
            continue
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        if not any(isinstance(t, ast.Attribute) and t.attr == "precedence" for t in targets):
            continue
        if not isinstance(node.value, ast.Dict):
            raise ValueError("Expected dictionary")
        for i, key in enumerate(node.value.keys):
            if isinstance(key, ast.Constant) and key.value == "+":
                v = node.value.values[i]
                if not isinstance(v, ast.Constant) or type(v.value) != int or not 0 <= v.value <= 10:
                    raise ValueError("Invalid precedence value")
                node.value.values[i] = ast.Constant(value=0)
                matches.append(node)
    if len(matches) != 1:
        raise ValueError("Expected one precedence assignment")
    return ast.dump(tree, include_attributes=False)

def allowed_calculator_repair(old: str, proposed: str) -> bool:
    try:
        return _shape(old) == _shape(proposed)
    except (ValueError, SyntaxError, RecursionError):
        return False

from pathlib import Path
from .write_file import write_file
from .path_guard import confined_path

def set_precedence(working_directory: str, operator: str, precedence: int) -> str:
    if operator != "+" or type(precedence) is not int or not 0 <= precedence <= 10:
        return "Error: only the approved plus-operator precedence integer may be edited"
    target = confined_path(working_directory, "pkg/calculator.py")
    source = target.read_text(encoding="utf-8")
    tree = ast.parse(source)
    candidates = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Assign, ast.AnnAssign)):
            continue
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        if not any(isinstance(t, ast.Attribute) and t.attr == "precedence" for t in targets) or not isinstance(node.value, ast.Dict):
            continue
        for key, value in zip(node.value.keys, node.value.values):
            if isinstance(key, ast.Constant) and key.value == operator and isinstance(value, ast.Constant) and type(value.value) is int:
                candidates.append(value)
    if len(candidates) != 1:
        return "Error: authorized edit target is ambiguous"
    node = candidates[0]
    lines = source.splitlines(keepends=True)
    if node.lineno != node.end_lineno:
        return "Error: authorized edit is not a single-line literal"
    line = lines[node.lineno - 1]
    # Fixture uses ASCII in the target line.
    if not line.isascii():
        return "Error: unsupported line encoding"
    lines[node.lineno - 1] = line[:node.col_offset] + str(precedence) + line[node.end_col_offset:]
    proposed = "".join(lines)
    if not allowed_calculator_repair(source, proposed):
        return "Error: unexpected code change"
    return write_file(working_directory, "pkg/calculator.py", proposed)

schema_set_precedence = {"type":"function","function":{"name":"set_precedence","description":"Safely edit only the explicitly approved + operator precedence integer in the synthetic calculator, leaving all other code unchanged. First inspect the calculator source.","parameters":{"type":"object","properties":{"operator":{"type":"string","enum":["+"]},"precedence":{"type":"integer","minimum":0,"maximum":10}},"required":["operator","precedence"],"additionalProperties":False}}}
