# constants/DownloadConstants.py
from __future__ import annotations

from typing import Dict, Any

from modules.display_utils import (
    display_config_doc,
    display_readme,
)
from modules.system_utils import run_script_dict
from modules.download_utils import (
    filter_downloads,
    view_missing_files,
    run_link_jobs,
)


# ---------------------------------------------------------------------
# CONFIG PATHS
# ---------------------------------------------------------------------

CONFIG_PATH = "config/Download.json"
TOOL_TYPE = "Downloads"
CONFIG_DOC = "doc/DownloadDoc.json"
README_PATH = "doc/DownloadReadMe.md"


# ---------------------------------------------------------------------
# JSON KEYS
# ---------------------------------------------------------------------

LINKS_SECTION = "links"
LINKS_CONFIGS_KEY = "LinksConfigs"
OUTPUT_PATH_KEY = "output_path"
EXTRACT_KEY = "extract"
EXTRACT_EXTENSIONS_KEY = "extract_extensions"

# ---------------------------------------------------------------------
# SCRIPT PATHS
# ---------------------------------------------------------------------

LINKS_TO_JSON_SCRIPT = "settings/downloads/links_to_json.py"


# ---------------------------------------------------------------------
# VALIDATION CONFIG
# ---------------------------------------------------------------------

VALIDATION_CONFIG: Dict[str, Any] = {
    "required_job_fields": {
        LINKS_SECTION: dict,
    },
}


# ---------------------------------------------------------------------
# SECONDARY VALIDATION
# ---------------------------------------------------------------------

SECONDARY_VALIDATION: Dict[str, Any] = {
    LINKS_SECTION: {
        "required_job_fields": {
            OUTPUT_PATH_KEY: str,
            EXTRACT_KEY: bool,
            EXTRACT_EXTENSIONS_KEY: list,
            LINKS_CONFIGS_KEY: list,
        },
        "allow_empty": True,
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
    LINKS_SECTION,
]

OPTIONAL_PLAN_COLUMNS: Dict[str, Any] = {}


# ---------------------------------------------------------------------
# DEPENDENCIES
# ---------------------------------------------------------------------

DEPENDENCIES = ["wget", "unzip", "p7zip-full"]


# ---------------------------------------------------------------------
# ACTIONS
# ---------------------------------------------------------------------

ACTIONS: Dict[str, Dict[str, Any]] = {
    "_meta": {"title": "Downloads"},

    "View Missing Files": {
        "verb": "view_missing_files",
        "prompt": "",
        "execute_state": "VIEW_MISSING",
        "post_state": "MENU_SELECTION",
        "skip_prepare_plan": True,
        "skip_confirm": True,
    },

    "Download Missing Files": {
        "verb": "download_missing_files",
        "prompt": "Download missing files now? [y/n]: ",
        "execute_state": "DOWNLOAD_MISSING",
        "post_state": "MENU_SELECTION",
        "skip_prepare_plan": False,
        "skip_confirm": False,
    },

    "Generate Links JSON": {
        "verb": "generate_links_json",
        "prompt": "Run links_to_json to generate a JSON config now? [y/n]: ",
        "execute_state": "LINKS_TO_JSON",
        "post_state": "MENU_SELECTION",
        "skip_group_select": True,
        "skip_prepare_plan": True,
        "skip_confirm": False,
    },

    "Show Downloads README": {
        "verb": "show_readme",
        "prompt": "",
        "execute_state": "SHOW_README",
        "post_state": "MENU_SELECTION",
        "skip_group_select": True,
        "skip_prepare_plan": True,
        "skip_confirm": True,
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
# FILTER DOWNLOADS STEPS
# ---------------------------------------------------------------------

FILTER_DOWNLOADS_EXEC = [
    {
        "phase": "exec",
        "fn": filter_downloads,
        "args": [
            "meta",
        ],
        "result": "filtered",
    },
]


# ---------------------------------------------------------------------
# VIEW MISSING FILES STEPS
# ---------------------------------------------------------------------

VIEW_MISSING_FILES_EXEC = [
    {
        "phase": "exec",
        "fn": view_missing_files,
        "args": [
            "filtered",
        ],
        "when": "filtered",
        "result": "view_missing_files_result",
    },
]


# ---------------------------------------------------------------------
# DOWNLOAD MISSING FILES STEPS
# ---------------------------------------------------------------------

DOWNLOAD_MISSING_FILES_EXEC = [
    {
        "phase": "exec",
        "fn": run_link_jobs,
        "args": [
            "filtered",
        ],
        "when": "filtered",
        "result": "links_ok",
    },
]


# ---------------------------------------------------------------------
# GENERATE LINKS JSON STEPS
# ---------------------------------------------------------------------

GENERATE_LINKS_JSON_EXEC = [
    {
        "phase": "exec",
        "fn": run_script_dict,
        "args": [
            [
                {
                    "script": LINKS_TO_JSON_SCRIPT,
                    "args": [],
                },
            ],
        ],
        "result": "json_ok",
    },
]


# ---------------------------------------------------------------------
# SHOW README STEPS
# ---------------------------------------------------------------------

SHOW_README_EXEC = [
    {
        "phase": "exec",
        "fn": display_readme,
        "args": [README_PATH],
        "result": "display_readme_result",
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
    "VIEW_MISSING": {
        "pipeline": [
            *FILTER_DOWNLOADS_EXEC,
            *VIEW_MISSING_FILES_EXEC,
        ],
        "label": "VIEW_MISSING_FILES_COMPLETE",
    },
    "DOWNLOAD_MISSING": {
        "pipeline": [
            *FILTER_DOWNLOADS_EXEC,
            *VIEW_MISSING_FILES_EXEC,
            *DOWNLOAD_MISSING_FILES_EXEC,
        ],
        "label": "DOWNLOAD_MISSING_FILES_COMPLETE",
    },
    "LINKS_TO_JSON": {
        "pipeline": [
            *GENERATE_LINKS_JSON_EXEC,
        ],
        "label": "GENERATE_LINKS_JSON_COMPLETE",
    },
    "SHOW_README": {
        "pipeline": [
            *SHOW_README_EXEC,
        ],
        "label": "DONE",
    },
    "SHOW_CONFIG_DOC": {
        "pipeline": [
            *SHOW_CONFIG_DOC_EXEC,
        ],
        "label": "DONE",
    },
}