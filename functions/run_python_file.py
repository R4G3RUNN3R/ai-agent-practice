import os
import re
import resource
import subprocess
import tempfile
from pathlib import Path
from .path_guard import OutsideWorkspace, confined_path

def _resource_limits():
    resource.setrlimit(resource.RLIMIT_CPU, (10, 10))
    resource.setrlimit(resource.RLIMIT_FSIZE, (1_000_000, 1_000_000))
    resource.setrlimit(resource.RLIMIT_AS, (256_000_000, 256_000_000))
    resource.setrlimit(resource.RLIMIT_NOFILE, (64, 64))

def run_python_file(working_directory: str, file_path: str, args: list[str] | None = None) -> str:
    try:
        target = confined_path(working_directory, file_path)
        if not target.is_file():
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if target.suffix != ".py":
            return f'Error: "{file_path}" is not a Python file'
        root = Path(working_directory).resolve(strict=True)
        relative = target.relative_to(root).as_posix()
        if relative not in {"main.py", "tests.py"} or target.stat().st_nlink != 1:
            return "Error: Script is not on the permitted execution list"
        args = [] if args is None else args
        if not isinstance(args, list) or len(args) > 10 or any(
            not isinstance(arg, str) or len(arg) > 200 or not re.fullmatch(r"[0-9 .+*/()-]+", arg)
            for arg in args
        ) or (relative == "tests.py" and args):
            return "Error: Only bounded calculator expression arguments are supported"
        command = [
            "/usr/bin/unshare", "-Urn", "/usr/bin/bwrap", "--unshare-user",
            "--unshare-pid", "--unshare-ipc", "--unshare-uts", "--share-net",
            "--die-with-parent", "--new-session", "--clearenv", "--cap-drop", "ALL",
            "--setenv", "PATH", "/usr/bin", "--setenv", "PYTHONDONTWRITEBYTECODE", "1",
            "--ro-bind", "/usr", "/usr", "--symlink", "usr/lib", "/lib",
            "--symlink", "usr/lib64", "/lib64", "--symlink", "usr/bin", "/bin",
            "--ro-bind", str(root), "/work", "--chdir", "/work",
            "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp",
            "/usr/bin/python3", "-B", relative, *args,
        ]
        with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
            process = subprocess.run(
                command, cwd=root, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                timeout=30, shell=False, env={"PATH": "/usr/bin"}, preexec_fn=_resource_limits,
            )
            out.seek(0); err.seek(0)
            stdout = out.read(10_001).decode("utf-8", errors="replace")[:10_000]
            stderr = err.read(10_001).decode("utf-8", errors="replace")[:10_000]
        output = []
        if process.returncode != 0:
            output.append(f"Process exited with code {process.returncode}")
        if stdout:
            output.append("STDOUT:\n" + stdout)
        if stderr:
            output.append("STDERR:\n" + stderr)
        if not stdout and not stderr:
            output.append("No output produced")
        return "\n".join(output)
    except OutsideWorkspace:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    except (OSError, ValueError, TypeError, RuntimeError, subprocess.SubprocessError):
        return "Error: executing Python file: isolated execution unavailable or failed"

schema_run_python_file = {"type":"function","function":{"name":"run_python_file","description":"Run calculator main.py with an optional arithmetic expression, or tests.py without arguments, in a sandbox.","parameters":{"type":"object","properties":{"file_path":{"type":"string","description":"main.py or tests.py, relative to calculator"},"args":{"type":"array","items":{"type":"string"},"description":"Optional list of calculator expression arguments"}},"required":["file_path"],"additionalProperties":False}}}
