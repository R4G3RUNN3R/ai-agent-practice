import stat
from itertools import islice
from .path_guard import OutsideWorkspace, confined_path

def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        target = confined_path(working_directory, directory)
        if not target.is_dir():
            return f'Error: "{directory}" is not a directory'
        lines = []
        for entry in sorted(islice(target.iterdir(), 1000), key=lambda item: item.name):
            if entry.is_symlink() or entry.name.startswith(".") or entry.name == "__pycache__":
                continue
            metadata = entry.lstat()
            if not (stat.S_ISREG(metadata.st_mode) or stat.S_ISDIR(metadata.st_mode)):
                continue
            lines.append(f"- {entry.name}: file_size={metadata.st_size} bytes, is_dir={stat.S_ISDIR(metadata.st_mode)}")
        return "\n".join(lines)
    except OutsideWorkspace:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    except (OSError, ValueError, TypeError, RuntimeError):
        return "Error: Unable to validate directory"

schema_get_files_info = {
    "type": "function",
    "function": {
        "name": "get_files_info",
        "description": "List names, file sizes and directory status in a relative directory of the calculator project.",
        "parameters": {
            "type": "object",
            "properties": {"directory": {"type": "string", "description": "Relative directory; use . for the root."}},
            "additionalProperties": False,
        },
    },
}
