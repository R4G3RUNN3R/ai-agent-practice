from pathlib import Path
import os
import tempfile
from .path_guard import OutsideWorkspace, confined_path

def write_file(working_directory: str, file_path: str, content: str) -> str:
    temporary = None
    try:
        target = confined_path(working_directory, file_path)
        if target.is_dir():
            return f'Error: Cannot write to "{file_path}" as it is a directory'
        if target.suffix not in {".txt", ".py", ".md"} or len(content) > 100_000:
            return "Error: File type or content size is not permitted"
        if target.exists() and (not target.is_file() or target.stat().st_nlink != 1):
            return "Error: Not a regular single-link file"
        target.parent.mkdir(parents=True, exist_ok=True)
        target = confined_path(working_directory, file_path)
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=target.parent, delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, target)
        temporary = None
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except OutsideWorkspace:
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    except (OSError, ValueError, TypeError, RuntimeError):
        return "Error: Unable to write file"
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)

schema_write_file = {"type":"function","function":{"name":"write_file","description":"Write or overwrite a bounded text or Python file inside the synthetic calculator workspace.","parameters":{"type":"object","properties":{"file_path":{"type":"string","description":"Relative path"},"content":{"type":"string","description":"Entire new file content"}},"required":["file_path","content"],"additionalProperties":False}}}
