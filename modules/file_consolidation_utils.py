#!/usr/bin/env python3
"""
file_consolidation_utils.py

Extract, consolidate, organize, identify duplicates, and archive files.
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
    archive_extensions: List[str] | None = None,
) -> List[Path]:
    """Find all files within the source directory, excluding archives."""
    source = Path(expand_path(source_directory))
    extensions = tuple(ext.lower() for ext in (archive_extensions or []))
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
    source_directory: str | None = None,
    return_mapping: bool = False,
) -> List[Path] | dict[Path, Path]:
    """Move files, optionally preserving paths and returning a source mapping."""
    destination = Path(expand_path(destination_directory))
    source_root = (
        Path(expand_path(source_directory)).resolve()
        if source_directory is not None
        else None
    )
    if source_root is not None:
        destination = destination.resolve()
    destination.mkdir(parents=True, exist_ok=True)
    moved = []
    mapping = {}
    for source in files:
        source = Path(source)
        if not source.is_file() or source.is_symlink():
            continue
        original = source.resolve()
        relative_path = (
            original.relative_to(source_root)
            if source_root is not None
            else Path(source.name)
        )
        target = destination / relative_path
        if not target.parent.resolve().is_relative_to(destination.resolve()):
            raise ValueError(
                f"Target directory is outside destination: {target.parent}"
            )
        target.parent.mkdir(parents=True, exist_ok=True)
        index = 1
        while target.exists() or target.is_symlink():
            target = target.with_name(
                f"{source.stem}_{index}{source.suffix}"
            )
            index += 1
        shutil.move(str(source), str(target))
        moved.append(target)
        mapping[original] = target.resolve()
        print(f"[OK] Moved: {source} -> {target}", flush=True)
    print(f"[OK] Total files moved: {len(moved)}")
    return mapping if return_mapping else moved

# ---------------------------------------------------------------------
# DUPLICATE FILE REMOVAL
# ---------------------------------------------------------------------

def find_duplicate_files(
    source_directory: str,
    remove_latest_creation_date: bool | None = None,
) -> List[Path]:
    """Find duplicates; None prioritizes organized files, True retains oldest, False newest."""
    source = Path(expand_path(source_directory)).resolve()
    paths = find_files(str(source))
    if remove_latest_creation_date is None:
        paths.sort(key=lambda path: (path.parent == source, path))
    else:
        paths.sort(key=lambda path: (get_creation_timestamp(path), str(path)), reverse=not remove_latest_creation_date)
    hashes: dict[str, List[Path]] = {}
    duplicates = []
    for path in paths:
        with path.open("rb") as handle:
            file_hash = hashlib.file_digest(handle, "sha256").hexdigest()
        candidates = hashes.setdefault(file_hash, [])
        retained = next((candidate for candidate in candidates if filecmp.cmp(path, candidate, shallow=False)), None)
        if retained is None:
            candidates.append(path)
        else:
            duplicates.append(path)
            print(f"[OK] Duplicate found: {path} -> Retained: {retained}", flush=True)
    print(f"[OK] Total duplicate files found: {len(duplicates)}")
    return duplicates


def remove_duplicate_files(
    duplicate_files: List[Path],
) -> List[Path]:
    """Delete the duplicate files selected by the preceding pipeline step."""
    removed = []
    for path in duplicate_files:
        path = Path(path)
        if path.is_file() and not path.is_symlink():
            path.unlink()
            removed.append(path)
            print(f"[OK] Duplicate removed: {path}", flush=True)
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
# FILE CREATION DATE
# ---------------------------------------------------------------------

def get_creation_timestamp(path: Path) -> float:
    """Return the best creation-time value exposed by the operating system.
    Windows exposes creation time as st_ctime. Platforms exposing st_birthtime
    use that. On platforms exposing neither, st_mtime is used as a documented
    fallback; it is not a true creation timestamp.
    """
    stat = path.stat()
    if hasattr(stat, "st_birthtime"):
        return stat.st_birthtime
    if os.name == "nt":
        return stat.st_ctime
    return stat.st_mtime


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


# ---------------------------------------------------------------------
# FIND REMOVED FILES
# ---------------------------------------------------------------------

def find_removed_files(
    removed_files_directory: str,
    archive_name: str,
) -> List[Path]:
    """Find files awaiting compression, excluding prior archives for this job."""
    destination = Path(expand_path(removed_files_directory)).resolve()
    if not destination.is_dir():
        print("[INFO] Removed files directory does not exist.")
        return []
    archive_stem = archive_name.strip()
    if archive_stem.lower().endswith(".zip"):
        archive_stem = archive_stem[:-4]
    files = []
    for path in find_files(str(destination)):
        if path.parent == destination and path.suffix.lower() == ".zip":
            if path.stem == archive_stem or path.stem.startswith(archive_stem + "_"):
                continue
        files.append(path)
    print(f"[OK] Files available for compression: {len(files)}")
    return files


# ---------------------------------------------------------------------
# ARCHIVE VERIFICATION
# ---------------------------------------------------------------------

def verify_archive(
    files: List[Path],
    archive_path: Path,
    source_directory: str,
) -> bool:
    """Verify ZIP integrity and compare every supplied file with its archived contents."""
    source = Path(expand_path(source_directory)).resolve()
    archive = Path(archive_path)
    if archive.is_symlink() or not archive.is_file():
        raise FileNotFoundError(f"Verified archive not found: {archive}")
    archive = archive.resolve()
    if not archive.is_relative_to(source):
        raise ValueError("Archive is outside the source directory.")
    with zipfile.ZipFile(archive, "r") as zip_file:
        bad_member = zip_file.testzip()
        if bad_member is not None:
            raise zipfile.BadZipFile(f"Archive integrity check failed at: {bad_member}")
        for path in files:
            path = Path(path)
            if path.is_symlink() or not path.is_file():
                raise ValueError(f"Invalid original file: {path}")
            path = path.resolve()
            relative_name = path.relative_to(source).as_posix()
            if path == archive:
                raise ValueError("Archive cannot be its own original file.")
            with path.open("rb") as original, zip_file.open(relative_name) as member:
                if hashlib.file_digest(original, "sha256").digest() != hashlib.file_digest(member, "sha256").digest():
                    raise zipfile.BadZipFile(f"Archive verification failed for: {relative_name}")
    return True


# ---------------------------------------------------------------------
# COMPRESS FILES
# ---------------------------------------------------------------------

def compress_files(
    files: List[Path],
    source_directory: str,
    archive_name: str,
) -> Path:
    """Create and verify a ZIP archive without deleting originals."""
    source = Path(expand_path(source_directory)).resolve()
    archive_name = archive_name.strip()
    if archive_name.lower().endswith(".zip"):
        archive_name = archive_name[:-4]
    if not archive_name or archive_name in {".", ".."} or "/" in archive_name or "\\" in archive_name:
        raise ValueError("Archive name must be a filename, not a path.")
    if not files:
        raise ValueError("No files were supplied for compression.")
    paths = []
    for path in files:
        path = Path(path)
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Invalid file for compression: {path}")
        path = path.resolve()
        path.relative_to(source)
        paths.append(path)
    archive = source / f"{archive_name}.zip"
    if archive.exists() or archive.is_symlink():
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        archive = source / f"{archive_name}_{timestamp}.zip"
    with archive.open("xb") as handle:
        try:
            with zipfile.ZipFile(handle, "w", compression=zipfile.ZIP_DEFLATED) as zip_file:
                for path in paths:
                    zip_file.write(path, arcname=path.relative_to(source))
            handle.flush()
            verify_archive(paths, archive, str(source))
        except Exception:
            handle.close()
            archive.unlink()
            raise
    print(f"[OK] Archive created and verified: {archive}")
    print(f"[OK] Total files archived: {len(paths)}")
    return archive


# ---------------------------------------------------------------------
# CLEANUP ARCHIVED FILES
# ---------------------------------------------------------------------

def cleanup_archived_files(
    files: List[Path],
    archive_path: Path,
    source_directory: str,
) -> List[Path]:
    """Delete original files only after verifying their archived contents."""
    source = Path(expand_path(source_directory)).resolve()
    verify_archive(files, archive_path, str(source))
    cleaned = []
    for path in files:
        path = Path(path)
        if path.is_symlink():
            raise ValueError(f"Original file became a symlink: {path}")
        path = path.resolve()
        path.relative_to(source)
        path.unlink()
        cleaned.append(path)
        print(f"[OK] Cleaned up archived file: {path}", flush=True)
    directories = sorted({path.parent for path in cleaned}, key=lambda item: len(item.parts), reverse=True)
    for directory in directories:
        current = directory
        while current != source:
            try:
                current.rmdir()
            except OSError:
                break
            current = current.parent
    print(f"[OK] Total original files cleaned up: {len(cleaned)}")
    return cleaned

# ---------------------------------------------------------------------
# EXTRACT REMOVED ARCHIVES
# ---------------------------------------------------------------------

def extract_removed_archives(
    removed_files_directory: str,
    archive_name: str,
) -> dict[Path, dict[str, Path]]:
    """Extract removed-file archives without deleting them."""
    destination = Path(expand_path(removed_files_directory)).resolve()
    archive_stem = archive_name.strip()
    if archive_stem.lower().endswith(".zip"):
        archive_stem = archive_stem[:-4]
    extracted = {}
    if not destination.is_dir():
        return extracted
    archives = sorted(
        path for path in destination.iterdir()
        if path.is_file()
        and not path.is_symlink()
        and path.suffix.lower() == ".zip"
        and (path.stem == archive_stem or path.stem.startswith(archive_stem + "_"))
    )
    for archive in archives:
        extracted[archive] = {}
        with zipfile.ZipFile(archive, "r") as handle:
            for member in handle.infolist():
                if member.is_dir():
                    continue
                relative = Path(member.filename)
                target = destination / relative
                if relative.is_absolute() or ".." in relative.parts or "\\" in member.filename:
                    raise ValueError(f"Invalid archive path: {member.filename}")
                if not target.resolve().is_relative_to(destination):
                    raise ValueError(f"Invalid archive path: {member.filename}")
                if member.filename in extracted[archive]:
                    raise ValueError(f"Duplicate archive member: {member.filename}")
                original = target
                index = 1
                if target.parent == destination and target.suffix.lower() == ".zip":
                    if target.stem == archive_stem or target.stem.startswith(archive_stem + "_"):
                        original = target.with_name(f"restored_{target.name}")
                        target = original
                while target.exists() or target.is_symlink():
                    target = original.with_name(f"{original.stem}_{index}{original.suffix}")
                    index += 1
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as output:
                    try:
                        with handle.open(member) as input_file:
                            shutil.copyfileobj(input_file, output)
                    except Exception:
                        output.close()
                        target.unlink()
                        raise
                timestamp = datetime(*member.date_time).timestamp()
                os.utime(target, (timestamp, timestamp))
                extracted[archive][member.filename] = target.resolve()
                print(f"[OK] Extracted: {target}", flush=True)
        print(f"[OK] Archive extracted: {archive}", flush=True)
    print(f"[OK] Total archives extracted: {len(extracted)}")
    return extracted


# ---------------------------------------------------------------------
# CLEANUP RESTORED ARCHIVES
# ---------------------------------------------------------------------

def cleanup_restored_archives(
    extracted_archives: dict[Path, dict[str, Path]],
    restored_files: dict[Path, Path] | None,
    source_directory: str,
    removed_files_directory: str,
) -> List[Path]:
    """Remove restored archives and empty directories after restoration."""
    source = Path(expand_path(source_directory)).resolve()
    destination = Path(expand_path(removed_files_directory)).resolve()
    restored_files = restored_files or {}
    cleaned = []
    for archive, extracted_files in extracted_archives.items():
        for path in extracted_files.values():
            target = restored_files.get(path)
            if target is None or not target.is_file() or not target.resolve().is_relative_to(source):
                raise ValueError(f"File was not restored: {path}")
        archive.unlink()
        cleaned.append(archive)
        print(f"[OK] Archive removed: {archive}", flush=True)
    for directory in sorted(destination.rglob("*"), key=lambda path: len(path.parts), reverse=True):
        if directory.is_dir() and not directory.is_symlink():
            if not any(directory.iterdir()):
                directory.rmdir()
                cleaned.append(directory)
                print(f"[OK] Directory removed: {directory}", flush=True)
    print(f"[OK] Total restored items cleaned up: {len(cleaned)}")
    return cleaned
