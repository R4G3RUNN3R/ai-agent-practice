from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.write_file import schema_write_file
from functions.run_python_file import schema_run_python_file
available_functions = [schema_get_files_info, schema_get_file_content, schema_write_file, schema_run_python_file]

import json
from pathlib import Path
from functions.repair_guard import allowed_calculator_repair, set_precedence, schema_set_precedence
available_functions.append(schema_set_precedence)
from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.write_file import write_file
from functions.run_python_file import run_python_file

WORKSPACE = Path(__file__).resolve().parent / "calculator"
FUNCTION_MAP = {
    "get_files_info": get_files_info,
    "get_file_content": get_file_content,
    "write_file": write_file,
    "run_python_file": run_python_file,
    "set_precedence": set_precedence,
}
ALLOWED = {
    "get_files_info": ({"directory"}, set()),
    "get_file_content": ({"file_path"}, {"file_path"}),
    "write_file": ({"file_path", "content"}, {"file_path", "content"}),
    "run_python_file": ({"file_path", "args"}, {"file_path"}),
    "set_precedence": ({"operator", "precedence"}, {"operator", "precedence"}),
}

def call_function(tool_call, verbose: bool = False) -> dict:
    name = tool_call.function.name
    def reply(content):
        return {"role": "tool", "tool_call_id": tool_call.id, "content": content}
    if name not in FUNCTION_MAP:
        return reply("Error: Unknown function")
    try:
        raw = tool_call.function.arguments or "{}"
        if len(raw) > 120_000:
            return reply("Error: Tool arguments too large")
        args = json.loads(raw)
        allowed, required = ALLOWED[name]
        if type(args) is not dict or not required <= args.keys() <= allowed:
            return reply("Error: Invalid tool arguments")
        if any(key not in {"args", "precedence"} and type(value) is not str for key, value in args.items()):
            return reply("Error: Invalid argument type")
        if "args" in args and (type(args["args"]) is not list or any(type(item) is not str for item in args["args"])):
            return reply("Error: Invalid argument type")
        if name == "write_file":
            path = Path(args["file_path"])
            if path.as_posix() == "pkg/calculator.py":
                original = (WORKSPACE / path).read_text(encoding="utf-8")
                if not allowed_calculator_repair(original, args["content"]):
                    return reply("Error: Repair is restricted to a minimal precedence-value change; preserve all other code.")
            elif path.suffix not in {".txt", ".md"}:
                return reply("Error: Only text fixtures and the approved calculator repair are writable")
        print(f" - Calling function: {name}" + (f"({args})" if verbose else ""))
        return reply(FUNCTION_MAP[name](working_directory=str(WORKSPACE), **args) or "(empty result)")
    except (AttributeError, TypeError, ValueError, OSError):
        return reply("Error: Invalid function call")
