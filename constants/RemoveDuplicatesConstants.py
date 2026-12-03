# constants/RemoveDuplicatesConstants.py
from __future__ import annotations

from typing import Dict, Any

from modules.display_utils import display_config_doc
from modules.system_utils import validate_directory_paths
from modules.file_consolidation_utils import (
    find_duplicate_files,
    move_files,
    find_removed_files,
    compress_files,
    cleanup_archived_files,
    extract_removed_archives,
    cleanup_restored_archives,
)


# ---------------------------------------------------------------------
# CONFIG PATHS
# ---------------------------------------------------------------------

CONFIG_PATH = "config/RemoveDuplicates.json"
TOOL_TYPE = "RemoveDuplicates"
CONFIG_DOC = "doc/RemoveDuplicatesDoc.json"


# ---------------------------------------------------------------------
# JSON KEYS
# ---------------------------------------------------------------------

DUPLICATE_KEYS_SECTION = "duplicate_keys"
SOURCE_DIRECTORY_KEY = "source_directory"
REMOVED_FILES_DIRECTORY_KEY = "removed_files_directory"
REMOVE_LATEST_CREATION_DATE_KEY = "remove_latest_creation_date"
COMPRESS_REMOVED_FILES_KEY = "compress_removed_files"
ARCHIVE_NAME_KEY = "archive_name"


# ---------------------------------------------------------------------
# VALIDATION CONFIG
# ---------------------------------------------------------------------

VALIDATION_CONFIG: Dict[str, Any] = {
    "required_job_fields": {
        DUPLICATE_KEYS_SECTION: dict,
    },
}


# ---------------------------------------------------------------------
# SECONDARY VALIDATION
# ---------------------------------------------------------------------

SECONDARY_VALIDATION: Dict[str, Any] = {
    DUPLICATE_KEYS_SECTION: {
        "required_job_fields": {
            SOURCE_DIRECTORY_KEY: str,
            REMOVED_FILES_DIRECTORY_KEY: str,
            REMOVE_LATEST_CREATION_DATE_KEY: bool,
            COMPRESS_REMOVED_FILES_KEY: bool,
            ARCHIVE_NAME_KEY: str,
        },
    },
}


# ---------------------------------------------------------------------
# USER REQUIREMENTS
# ---------------------------------------------------------------------

REQUIRED_USER = "standard"


# ---------------------------------------------------------------------
# PLAN CONFIG
# ---------------------------------------------------------------------

PLAN_COLUMN_ORDER = [
    DUPLICATE_KEYS_SECTION,
]

OPTIONAL_PLAN_COLUMNS: Dict[str, Any] = {}


# ---------------------------------------------------------------------
# DEPENDENCIES
# ---------------------------------------------------------------------

DEPENDENCIES = []


# ---------------------------------------------------------------------
# ACTIONS
# ---------------------------------------------------------------------

ACTIONS: Dict[str, Dict[str, Any]] = {
    "_meta": {"title": "Remove Duplicates"},

    "Find Duplicate Files": {
        "verb": "find_duplicate_files",
        "prompt": "Find duplicate files? [y/n]: ",
        "execute_state": "FIND_DUPLICATE_FILES",
        "post_state": "MENU_SELECTION",
        "skip_prepare_plan": False,
        "skip_confirm": False,
    },

    "Move Duplicate Files": {
        "verb": "move_duplicate_files",
        "prompt": "Find and move duplicate files? [y/n]: ",
        "execute_state": "MOVE_DUPLICATE_FILES",
        "post_state": "MENU_SELECTION",
        "skip_prepare_plan": False,
        "skip_confirm": False,
    },

    "Compress Removed Files": {
        "verb": "compress_removed_files",
        "prompt": "Compress and clean up files in the removed-files directory? [y/n]: ",
        "execute_state": "COMPRESS_REMOVED_FILES",
        "post_state": "MENU_SELECTION",
        "skip_prepare_plan": False,
        "skip_confirm": False,
    },

    "Run All Removal Steps": {
        "verb": "run_all",
        "prompt": "Run all configured duplicate removal steps? [y/n]: ",
        "execute_state": "RUN_ALL",
        "post_state": "MENU_SELECTION",
        "skip_prepare_plan": False,
        "skip_confirm": False,
    },

    "Restore Duplicate Files": {
        "verb": "restore_duplicate_files",
        "prompt": "Restore removed duplicate files? [y/n]: ",
        "execute_state": "RESTORE_DUPLICATE_FILES",
        "post_state": "MENU_SELECTION",
        "skip_prepare_plan": False,
        "skip_confirm": False,
    },

    "Show config help": {
        "verb": "help",
        "prompt": "Show config help now? [y/n]: ",
        "execute_state": "SHOW_CONFIG_DOC",
        "post_state": "MENU_SELECTION",
        "skip_group_select": True,
        "skip_prepare_plan": True,
        "skip_confirm": True,
    },

    "Cancel": {
        "verb": "cancel",
        "prompt": "",
        "execute_state": "FINALIZE",
        "post_state": "FINALIZE",
        "skip_prepare_plan": True,
    },
}


# ---------------------------------------------------------------------
# VALIDATE PATHS STEPS
# ---------------------------------------------------------------------

VALIDATE_PATHS_PRE = [
    {
        "phase": "pre",
        "fn": validate_directory_paths,
        "args": [
            f"meta.{DUPLICATE_KEYS_SECTION}.{SOURCE_DIRECTORY_KEY}",
            f"meta.{DUPLICATE_KEYS_SECTION}.{REMOVED_FILES_DIRECTORY_KEY}",
        ],
        "result": "paths_valid",
    },
]


# ---------------------------------------------------------------------
# FIND DUPLICATE FILES STEPS
# ---------------------------------------------------------------------

FIND_DUPLICATE_FILES_EXEC = [
    {
        "phase": "exec",
        "fn": find_duplicate_files,
        "args": [
            f"meta.{DUPLICATE_KEYS_SECTION}.{SOURCE_DIRECTORY_KEY}",
            f"meta.{DUPLICATE_KEYS_SECTION}.{REMOVE_LATEST_CREATION_DATE_KEY}",
        ],
        "when": "paths_valid",
        "result": "duplicate_files",
    },
]


# ---------------------------------------------------------------------
# MOVE DUPLICATE FILES STEPS
# ---------------------------------------------------------------------

MOVE_DUPLICATE_FILES_EXEC = [
    {
        "phase": "exec",
        "fn": move_files,
        "args": [
            "duplicate_files",
            f"meta.{DUPLICATE_KEYS_SECTION}.{REMOVED_FILES_DIRECTORY_KEY}",
            f"meta.{DUPLICATE_KEYS_SECTION}.{SOURCE_DIRECTORY_KEY}",
        ],
        "when": ["paths_valid", "duplicate_files"],
        "result": "moved_files",
    },
]


# ---------------------------------------------------------------------
# COMPRESS REMOVED FILES STEPS
# ---------------------------------------------------------------------

COMPRESS_REMOVED_FILES_EXEC = [
    {
        "phase": "exec",
        "fn": find_removed_files,
        "args": [
            f"meta.{DUPLICATE_KEYS_SECTION}.{REMOVED_FILES_DIRECTORY_KEY}",
            f"meta.{DUPLICATE_KEYS_SECTION}.{ARCHIVE_NAME_KEY}",
        ],
        "when": [
            "paths_valid",
            f"meta.{DUPLICATE_KEYS_SECTION}.{COMPRESS_REMOVED_FILES_KEY}",
        ],
        "result": "removed_files",
    },
    {
        "phase": "exec",
        "fn": compress_files,
        "args": [
            "removed_files",
            f"meta.{DUPLICATE_KEYS_SECTION}.{REMOVED_FILES_DIRECTORY_KEY}",
            f"meta.{DUPLICATE_KEYS_SECTION}.{ARCHIVE_NAME_KEY}",
        ],
        "when": ["paths_valid", "removed_files"],
        "result": "archive_path",
    },
]


# ---------------------------------------------------------------------
# CLEANUP REMOVED FILES STEPS
# ---------------------------------------------------------------------

CLEANUP_REMOVED_FILES_EXEC = [
    {
        "phase": "exec",
        "fn": cleanup_archived_files,
        "args": [
            "removed_files",
            "archive_path",
            f"meta.{DUPLICATE_KEYS_SECTION}.{REMOVED_FILES_DIRECTORY_KEY}",
        ],
        "when": ["paths_valid", "removed_files", "archive_path"],
        "result": "cleanup_result",
    },
]


# ---------------------------------------------------------------------
# RESTORE DUPLICATE FILES STEPS
# ---------------------------------------------------------------------

RESTORE_DUPLICATE_FILES_EXEC = [
    {
        "phase": "exec",
        "fn": extract_removed_archives,
        "args": [
            f"meta.{DUPLICATE_KEYS_SECTION}.{REMOVED_FILES_DIRECTORY_KEY}",
            f"meta.{DUPLICATE_KEYS_SECTION}.{ARCHIVE_NAME_KEY}",
        ],
        "when": "paths_valid",
        "result": "extracted_archives",
    },
    {
        "phase": "exec",
        "fn": find_removed_files,
        "args": [
            f"meta.{DUPLICATE_KEYS_SECTION}.{REMOVED_FILES_DIRECTORY_KEY}",
            f"meta.{DUPLICATE_KEYS_SECTION}.{ARCHIVE_NAME_KEY}",
        ],
        "when": "paths_valid",
        "result": "removed_files",
    },
    {
        "phase": "exec",
        "fn": move_files,
        "args": [
            "removed_files",
            f"meta.{DUPLICATE_KEYS_SECTION}.{SOURCE_DIRECTORY_KEY}",
            f"meta.{DUPLICATE_KEYS_SECTION}.{REMOVED_FILES_DIRECTORY_KEY}",
            True,
        ],
        "when": ["paths_valid", "removed_files"],
        "result": "restored_files",
    },
]


# ---------------------------------------------------------------------
# CLEANUP RESTORED FILES STEPS
# ---------------------------------------------------------------------

CLEANUP_RESTORED_FILES_EXEC = [
    {
        "phase": "exec",
        "fn": cleanup_restored_archives,
        "args": [
            "extracted_archives",
            "restored_files",
            f"meta.{DUPLICATE_KEYS_SECTION}.{SOURCE_DIRECTORY_KEY}",
            f"meta.{DUPLICATE_KEYS_SECTION}.{REMOVED_FILES_DIRECTORY_KEY}",
        ],
        "when": "paths_valid",
        "result": "restore_cleanup_result",
    },
]

# ---------------------------------------------------------------------
# SHOW CONFIG HELP STEPS
# ---------------------------------------------------------------------

SHOW_CONFIG_DOC_EXEC = [
    {
        "phase": "exec",
        "fn": display_config_doc,
        "args": [CONFIG_DOC],
        "result": "display_config_doc_result",
    },
]


# ---------------------------------------------------------------------
# PIPELINES
# ---------------------------------------------------------------------

PIPELINE_STATES: Dict[str, Dict[str, Any]] = {
    "FIND_DUPLICATE_FILES": {
        "pipeline": [
            *VALIDATE_PATHS_PRE,
            *FIND_DUPLICATE_FILES_EXEC,
        ],
        "label": "FIND_DUPLICATE_FILES_COMPLETE",
    },

    "MOVE_DUPLICATE_FILES": {
        "pipeline": [
            *VALIDATE_PATHS_PRE,
            *FIND_DUPLICATE_FILES_EXEC,
            *MOVE_DUPLICATE_FILES_EXEC,
        ],
        "label": "MOVE_DUPLICATE_FILES_COMPLETE",
    },

    "COMPRESS_REMOVED_FILES": {
        "pipeline": [
            *VALIDATE_PATHS_PRE,
            *COMPRESS_REMOVED_FILES_EXEC,
            *CLEANUP_REMOVED_FILES_EXEC,
        ],
        "label": "COMPRESS_REMOVED_FILES_COMPLETE",
    },

    "RUN_ALL": {
        "pipeline": [
            *VALIDATE_PATHS_PRE,
            *FIND_DUPLICATE_FILES_EXEC,
            *MOVE_DUPLICATE_FILES_EXEC,
            *COMPRESS_REMOVED_FILES_EXEC,
            *CLEANUP_REMOVED_FILES_EXEC,
        ],
        "label": "RUN_ALL_COMPLETE",
    },


    "RESTORE_DUPLICATE_FILES": {
        "pipeline": [
            *VALIDATE_PATHS_PRE,
            *RESTORE_DUPLICATE_FILES_EXEC,
            *CLEANUP_RESTORED_FILES_EXEC,
        ],
        "label": "RESTORE_DUPLICATE_FILES_COMPLETE",
    },

    "SHOW_CONFIG_DOC": {
        "pipeline": [
            *SHOW_CONFIG_DOC_EXEC,
        ],
        "label": "DONE",
    },
}
