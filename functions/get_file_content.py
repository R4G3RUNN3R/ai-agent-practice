import os
import stat
from config import MAX_CHARS
from .path_guard import OutsideWorkspace, confined_path

def get_file_content(working_directory: str, file_path: str) -> str:
    try:
        target = confined_path(working_directory, file_path)
        if not target.is_file():
            return f'Error: File not found or is not a regular file: "{file_path}"'
        fd = os.open(target, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "r", encoding="utf-8") as handle:
            meta = os.fstat(handle.fileno())
            if not stat.S_ISREG(meta.st_mode) or meta.st_nlink != 1:
                return f'Error: File not found or is not a regular file: "{file_path}"'
            result = handle.read(MAX_CHARS)
            if handle.read(1):
                result += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
            return result
    except OutsideWorkspace:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    except (OSError, ValueError, TypeError, RuntimeError):
        return f'Error: File not found or is not a regular file: "{file_path}"'

schema_get_file_content = {"type":"function","function":{"name":"get_file_content","description":"Read bounded text from a relative calculator file.","parameters":{"type":"object","properties":{"file_path":{"type":"string","description":"Relative file path"}},"required":["file_path"],"additionalProperties":False}}}
