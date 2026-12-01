#!/usr/bin/env python3
"""
file_consolidation_utils.py

Extract archives and consolidate files into a flat destination directory.
"""

from __future__ import annotations

import shutil
import os
import zipfile
import tarfile
import hashlib
import filecmp
import subprocess
from pathlib import Path
from typing import List
from datetime import datetime

from modules.system_utils import expand_path


# ---------------------------------------------------------------------
# PATH VALIDATION
# ---------------------------------------------------------------------

def validate_consolidation_paths(
    source_directory: str,
    destination_directory: str,
) -> bool:
    """Validate source and destination directories."""
    source = Path(expand_path(source_directory)).resolve()
    destination = Path(expand_path(destination_directory)).resolve()
    if not source.is_dir():
        raise NotADirectoryError(source)
    if destination == source or destination.is_relative_to(source):
        raise ValueError("Destination must be outside the source directory.")
    if destination.exists() and not destination.is_dir():
        raise NotADirectoryError(destination)
    return True


# ---------------------------------------------------------------------
# ARCHIVE COLLECTION
# ---------------------------------------------------------------------

def find_archives(
    source_directory: str,
    archive_extensions: List[str],
) -> List[Path]:
    """Find all archives within the source directory."""
    source = Path(expand_path(source_directory))
    extensions = tuple(ext.lower() for ext in archive_extensions)
    archives = []
    for path in source.rglob("*"):
        if path.is_file() and not path.is_symlink():
            if path.name.lower().endswith(extensions):
                archives.append(path)
                print(f"[OK] Archive found: {path}", flush=True)
    print(f"[OK] Archives found: {len(archives)}")
    return archives


# ---------------------------------------------------------------------
# ARCHIVE EXTRACTION
# ---------------------------------------------------------------------

def extract_archives(
    archives: List[Path],
    archive_extensions: List[str],
) -> List[Path]:
    """Extract archives and nested archives, preserving file timestamps."""
    extensions = tuple(ext.lower() for ext in archive_extensions)
    pending = list(archives)
    extracted = []
    seen = set()
    seven_zip = (
        shutil.which("7z")
        or shutil.which("7zz")
        or shutil.which("7za")
    )
    while pending:
        archive = pending.pop(0).resolve()
        if archive in seen:
            continue
        seen.add(archive)
        directory = archive.parent / f"{archive.name}_extracted"
        if directory.exists():
            raise FileExistsError(
                f"Extraction directory already exists: {directory}"
            )
        directory.mkdir()
        print(f"[INFO] Extracting archive: {archive}", flush=True)
        try:
            if zipfile.is_zipfile(archive):
                with zipfile.ZipFile(archive) as handle:
                    for member in handle.infolist():
                        path = Path(handle.extract(member, directory))
                        if member.is_dir():
                            continue
                        timestamp = datetime(*member.date_time).timestamp()
                        os.utime(path, (timestamp, timestamp))
            elif tarfile.is_tarfile(archive):
                with tarfile.open(archive, "r:*") as handle:
                    handle.extractall(directory, filter="data")
            elif archive.suffix.lower() in (".rar", ".7z"):
                if not seven_zip:
                    raise RuntimeError(
                        "7-Zip is required to extract RAR and 7z archives."
                    )
                subprocess.run(
                    [
                        seven_zip,
                        "x",
                        str(archive),
                        f"-o{directory}",
                        "-y",
                        "-p",
                    ],
                    check=True,
                    stdin=subprocess.DEVNULL,
                )
            else:
                raise ValueError(f"Unsupported archive: {archive}")
        except Exception:
            shutil.rmtree(directory)
            raise
        extracted.append(directory)
        for path in directory.rglob("*"):
            if path.is_file() and not path.is_symlink():
                print(f"[OK] Extracted: {path}", flush=True)
                if path.name.lower().endswith(extensions):
                    pending.append(path)
        print(f"[OK] Archive extracted: {archive}", flush=True)
    print(f"[OK] Total archives extracted: {len(extracted)}")
    return extracted


# ---------------------------------------------------------------------
# FILE COLLECTION
# ---------------------------------------------------------------------

def find_files(
    source_directory: str,
    archive_extensions: List[str],
) -> List[Path]:
    """Find all files within the source directory, excluding archives."""
    source = Path(expand_path(source_directory))
    extensions = tuple(ext.lower() for ext in archive_extensions)
    files = []
    for path in source.rglob("*"):
        if path.is_file() and not path.is_symlink():
            if not path.name.lower().endswith(extensions):
                files.append(path)
                print(f"[OK] File found: {path}", flush=True)
    print(f"[OK] Files found: {len(files)} in {source_directory}")
    return files

# ---------------------------------------------------------------------
# FILE COLLECTION BY EXTENSION
# ---------------------------------------------------------------------

def find_extracted_files(
    extracted_directories: List[Path],
    archive_extensions: List[str],
) -> List[Path]:
    """Find files within extracted archive directories."""
    files = []
    for directory in extracted_directories:
        files.extend(
            find_files(str(directory), archive_extensions)
        )
    files = list(dict.fromkeys(files))
    print(f"[OK] Total unique extracted files found: {len(files)}")
    return files

# ---------------------------------------------------------------------
# FILE COLLECTION BY EXTENSION
# ---------------------------------------------------------------------

def find_files_by_extension(
    source_directory: str,
    file_extensions: List[str],
) -> List[Path]:
    """Find files matching extensions or all files if the list is empty."""
    source = Path(expand_path(source_directory))
    extensions = tuple(ext.lower() for ext in file_extensions)
    files = []
    for path in source.iterdir():
        if path.is_file() and not path.is_symlink():
            if not extensions or path.name.lower().endswith(extensions):
                files.append(path)
    return files

# ---------------------------------------------------------------------
# EXTRACTION CLEANUP
# ---------------------------------------------------------------------

def cleanup_extracted_directories(
    extracted_directories: List[Path],
) -> List[Path]:
    """Recursively remove generated extraction directories."""
    removed = []
    for directory in sorted(
        set(extracted_directories),
        key=lambda path: len(path.parts),
        reverse=True,
    ):
        if directory.is_dir() and not directory.is_symlink():
            shutil.rmtree(directory)
            removed.append(directory)
            print(f"[OK] Directory removed: {directory}", flush=True)
    print(f"[OK] Total extraction directories removed: {len(removed)}")
    return removed

# ---------------------------------------------------------------------
# FILE CONSOLIDATION
# ---------------------------------------------------------------------

def copy_files(
    files: List[Path],
    destination_directory: str,
) -> List[Path]:
    """Copy files into a flat destination directory."""
    destination = Path(expand_path(destination_directory))
    destination.mkdir(parents=True, exist_ok=True)
    copied = []
    for source in files:
        target = destination / source.name
        index = 1
        while target.exists() or target.is_symlink():
            target = destination / f"{source.stem}_{index}{source.suffix}"
            index += 1
        shutil.copy2(source, target)
        copied.append(target)
        print(f"[OK] Copied: {source} -> {target}", flush=True)
    print(f"[OK] Total files copied: {len(copied)}")
    return copied


def move_files(
    files: List[Path],
    destination_directory: str,
) -> List[Path]:
    """Move files into a flat destination directory."""
    destination = Path(expand_path(destination_directory))
    destination.mkdir(parents=True, exist_ok=True)
    moved = []
    for source in files:
        target = destination / source.name
        index = 1
        while target.exists() or target.is_symlink():
            target = destination / f"{source.stem}_{index}{source.suffix}"
            index += 1
        shutil.move(str(source), str(target))
        moved.append(target)
        print(f"[OK] Moved: {source} -> {target}", flush=True)
    print(f"[OK] Total files moved: {len(moved)}")
    return moved


# ---------------------------------------------------------------------
# DUPLICATE FILE REMOVAL
# ---------------------------------------------------------------------

def remove_duplicate_files(
    destination_directory: str,
) -> List[Path]:
    """Remove duplicate files, prioritizing previously organized files."""
    destination = Path(expand_path(destination_directory))
    hashes = {}
    removed = []
    paths = sorted(destination.rglob("*"))
    organized = [path for path in paths if path.parent != destination]
    unorganized = [path for path in paths if path.parent == destination]
    for path in organized + unorganized:
        if not path.is_file() or path.is_symlink():
            continue
        with path.open("rb") as handle:
            file_hash = hashlib.file_digest(handle, "sha256").hexdigest()
        if file_hash in hashes:
            if filecmp.cmp(path, hashes[file_hash], shallow=False):
                path.unlink()
                removed.append(path)
                print(f"[OK] Duplicate removed: {path} -> Retained: {hashes[file_hash]}", flush=True)
        else:
            hashes[file_hash] = path
    print(f"[OK] Total duplicate files removed: {len(removed)}")
    return removed

# ---------------------------------------------------------------------
# ORGANIZE FILES
# ---------------------------------------------------------------------

def organize_files(
    source_directory: str,
    organization_keys: dict,
) -> List[Path]:
    """Organize files into configured category directories."""
    moved = []
    for category, settings in organization_keys.items():
        files = find_files_by_extension(
            source_directory,
            settings["extensions"],
        )
        if files:
            print(f"[OK] Organizing {category.capitalize()}: {len(files)} files")
            moved.extend(move_files(files, settings["directory"]))
    print(f"[OK] Total files organized: {len(moved)}")
    return moved


# ---------------------------------------------------------------------
# FILE DATE DETECTION
# ---------------------------------------------------------------------

def get_file_date(
    path: Path,
    embedded_date: bool = True,
) -> datetime:
    """Return embedded capture date or file modification date."""
    if embedded_date:
        try:
            result = subprocess.run(
                [
                    "exiftool",
                    "-s3",
                    "-d", "%Y-%m-%d %H:%M:%S",
                    "-DateTimeOriginal",
                    "-CreateDate",
                    str(path),
                ],
                capture_output=True,
                text=True,
                check=True,
                timeout=10,
            )
            for value in result.stdout.splitlines():
                try:
                    file_date = datetime.strptime(
                        value.strip(),
                        "%Y-%m-%d %H:%M:%S",
                    )
                    print(f"[OK] Embedded date: {path.name} -> {file_date}", flush=True)
                    return file_date
                except ValueError:
                    continue
        except (OSError, subprocess.SubprocessError):
            pass
    file_date = datetime.fromtimestamp(path.stat().st_mtime)
    print(f"[OK] Modification date: {path.name} -> {file_date}", flush=True)
    return file_date


# ---------------------------------------------------------------------
# ORGANIZE FILES BY YEAR
# ---------------------------------------------------------------------

def organize_files_by_year(
    directories: List[str],
    embedded_date: bool = True,
) -> List[Path]:
    """Organize files by embedded capture or modification year."""
    moved = []
    for directory in directories:
        source = Path(expand_path(directory))
        if not source.is_dir():
            continue
        for path in list(source.iterdir()):
            if not path.is_file() or path.is_symlink():
                continue
            year = get_file_date(path, embedded_date).year
            destination = source / str(year)
            destination.mkdir(exist_ok=True)
            target = destination / path.name
            index = 1
            while target.exists() or target.is_symlink():
                target = destination / f"{path.stem}_{index}{path.suffix}"
                index += 1
            shutil.move(str(path), str(target))
            moved.append(target)
    print(f"[OK] Total files organized by year: {len(moved)}")
    return moved


# ---------------------------------------------------------------------
# ORGANIZE FILES BY MONTH
# ---------------------------------------------------------------------

def organize_files_by_month(
    directories: List[str],
    year_patterns: List[str],
    embedded_date: bool = True,
) -> List[Path]:
    """Organize files within year directories by embedded capture or modification month."""
    moved = []
    for directory in directories:
        source = Path(expand_path(directory))
        if not source.is_dir():
            continue
        for pattern in year_patterns:
            for year_directory in source.glob(pattern):
                if not year_directory.is_dir() or year_directory.is_symlink():
                    continue
                for path in list(year_directory.iterdir()):
                    if not path.is_file() or path.is_symlink():
                        continue
                    month = get_file_date(path, embedded_date).strftime("%m-%B")
                    destination = year_directory / month
                    destination.mkdir(exist_ok=True)
                    target = destination / path.name
                    index = 1
                    while target.exists() or target.is_symlink():
                        target = destination / f"{path.stem}_{index}{path.suffix}"
                        index += 1
                    shutil.move(str(path), str(target))
                    moved.append(target)
    print(f"[OK] Total files organized by month: {len(moved)}")
    return moved