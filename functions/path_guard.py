from pathlib import Path

class OutsideWorkspace(ValueError):
    pass

def confined_path(working_directory: str, relative_path: str) -> Path:
    root = Path(working_directory).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Invalid working directory")
    relative = Path(relative_path)
    if relative.is_absolute() or any(part.startswith(".") for part in relative.parts):
        raise OutsideWorkspace()
    # Refuse symlinks even if currently internal; future writes/execution must not follow them.
    current = root
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            raise OutsideWorkspace()
    resolved = current.resolve()
    if not resolved.is_relative_to(root):
        raise OutsideWorkspace()
    return resolved
