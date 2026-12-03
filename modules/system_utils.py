#!/usr/bin/env python3
"""
system_utils.py
"""

import os
import subprocess
from pathlib import Path
from typing import List, Set, Optional, Dict, Any


# ---------------------------------------------------------------------
# HELPERS
# ---------------------------------------------------------------------

def expand_path(path):
    """Expand ~ in filesystem paths."""
    return os.path.expanduser(path)


def load_skip_list(skip_list_file: Optional[str]) -> Set[str]:
    """Load skip list values from file."""
    if not skip_list_file:
        return set()
    skip_list_file = expand_path(skip_list_file)
    if not os.path.exists(skip_list_file):
        return set()
    with open(skip_list_file, "r", encoding="utf-8") as f:
        return {line.strip() for line in f if line.strip()}


def check_account(expected_user="standard"):
    """Return True if script is run by the expected user type ("standard" vs "root")"""
    is_root = os.geteuid() == 0
    expected_user = expected_user.lower()
    if expected_user == "standard" and is_root:
        print("Please run this script as a standard (non-root) user.")
        return False
    elif expected_user == "root" and not is_root:
        print("Please run this script as root.")
        return False
    return True


# ---------------------------------------------------------------------
# COMMAND EXECUTION
# ---------------------------------------------------------------------

def run_script_dict(scripts: List[Dict[str, Any]]) -> bool:
    """Run script dict entries: {'script': 'path', 'args': [...]} and return True if all succeed."""
    script_runners = {
        ".sh":   ["bash"],
        ".bash": ["bash"],
        ".py":   ["python3"],
    }
    for entry in scripts:
        script = entry.get("script")
        args   = entry.get("args", [])
        if not script:
            raise ValueError("Script entry missing 'script' key")
        script_path = Path(script).expanduser()
        if not script_path.exists():
            raise FileNotFoundError(f"Script not found: {script_path}")
        ext = script_path.suffix.lower()
        if ext in script_runners:
            cmd = script_runners[ext] + [str(script_path)] + list(args)
        else:
            cmd = [str(script_path)] + list(args)
        subprocess.run(cmd, check=True)
    return True


def run_cmd(
    cmd: List[str],
    *,
    check: bool = True,
    timeout: int | float | None = None,
    stream: bool = False,
    show_cmd: bool = True,
) -> subprocess.CompletedProcess | None:
    """Run a command; stream=True inherits terminal output instead of capturing it.

    show_cmd=False hides only the command line, not output or errors.
    Return CompletedProcess (stdout/stderr are None when streaming), or None on failure.
    """
    if show_cmd:
        print(f"[CMD] {' '.join(cmd)}", flush=True)
    try:
        result = subprocess.run(
            cmd,
            capture_output=not stream,
            text=True,
            check=False,
            timeout=timeout,
        )
        stdout = (result.stdout or "").strip()
        stderr = (result.stderr or "").strip()
        if stdout:
            print(stdout)
        if stderr:
            print(stderr)
        if check and result.returncode != 0:
            print(f"[ERROR] Command exited with code {result.returncode}")
            return None
        return result
    except subprocess.TimeoutExpired as e:
        print(f"[ERROR] Command timed out: {' '.join(cmd)}")
        return None
    except Exception as e:
        print(f"[ERROR] Unexpected failure: {e}")
        return None

# ---------------------------------------------------------------------
# FILE UTILITIES
# ---------------------------------------------------------------------

def read_text_file(file_path: str) -> list[str]:
    """Read non-empty, non-comment lines from a text file."""
    path = Path(expand_path(file_path))
    with path.open("r", encoding="utf-8") as f:
        return [
            line.strip()
            for line in f
            if line.strip() and not line.strip().startswith("#")
        ]


def write_text_file(file_path: str, lines: list[str]) -> bool:
    """Write a list of strings to a text file."""
    path = Path(expand_path(file_path))
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for line in lines:
            f.write(f"{line}\n")
    return True


def scan_files(
    directory: str,
    extensions: list[str],
) -> list[str]:
    """Return a sorted list of filenames without extensions."""
    path = Path(expand_path(directory))

    if not path.is_dir():
        raise FileNotFoundError(
            f"Directory not found: {path}"
        )
    extensions = {ext.lower() for ext in extensions}
    filenames = {
        file.stem
        for file in path.rglob("*")
        if file.is_file()
        and file.suffix.lower() in extensions
    }
    return sorted(filenames, key=str.casefold)


def find_missing_items(
    wanted: list[str],
    existing: list[str],
) -> list[str]:
    """Return wanted items that do not exist in the existing list."""
    existing_items = {item.casefold() for item in existing}
    return [
        item
        for item in wanted
        if item.casefold() not in existing_items
    ]

# ---------------------------------------------------------------------
# ENSURE DIRECTORY
# ---------------------------------------------------------------------

def ensure_directory(directory: str) -> str:
    """Ensure a directory exists and is writable."""
    path = Path(expand_path(directory))
    print(f"[INFO] Checking directory: {path}")
    if not path.exists():
        print(f"[INFO] Creating directory: {path}")
        path.mkdir(parents=True, exist_ok=True)
    if not path.is_dir():
        raise RuntimeError(f"Path is not a directory: {path}")
    if not os.access(path, os.W_OK | os.X_OK):
        raise RuntimeError(f"Directory is not writable: {path}")
    print(f"[OK] Directory available: {path}")
    return str(path)

# ---------------------------------------------------------------------
# VALIDATE DIRECTORY PATHS
# ---------------------------------------------------------------------

def validate_directory_paths(
    source_directory: str,
    destination_directory: str,
    allow_source_inside_destination: bool = False,
) -> bool:
    """Validate source and destination directories."""
    source = Path(expand_path(source_directory)).resolve()
    destination = Path(expand_path(destination_directory)).resolve()
    if not source.is_dir():
        raise NotADirectoryError(source)
    if destination == source or destination.is_relative_to(source):
        raise ValueError(
            "Destination must be outside the source directory."
        )
    if not allow_source_inside_destination and source.is_relative_to(destination):
        raise ValueError(
            "Source must be outside the destination directory."
        )
    if destination.exists() and not destination.is_dir():
        raise NotADirectoryError(destination)
    return True