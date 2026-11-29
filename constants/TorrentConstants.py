
# constants/TorrentConstants.py
from __future__ import annotations

from typing import Dict, Any

from modules.display_utils import (
    display_config_doc,
    display_text_list,
    display_readme,
)

from modules.system_utils import (
    run_cmd,
    read_text_file,
    write_text_file,
    scan_files,
    find_missing_items,
    ensure_directory,
)

from modules.prowlarr_client_utils import (
    check_prowlarr,
    get_prowlarr_api_key,
    search_torrents,
)

from modules.torrent_utils import (
    display_torrent_results,
    filter_torrent_results,
    select_torrent_results,
    remove_duplicate_torrents,
)

from modules.ktorrent_client_utils import (
    check_ktorrent,
    get_ktorrent_groups,
    get_ktorrent_torrents,
    ensure_ktorrent_group,
    configure_ktorrent_directories,
    submit_torrent_results,
)

# ---------------------------------------------------------------------
# CONFIG PATHS
# ---------------------------------------------------------------------

CONFIG_PATH = "config/Torrent.json"
TOOL_TYPE = "Torrents"
CONFIG_DOC = "doc/TorrentDoc.json"
README_PATH = "doc/ProwlarrReadMe.md"

PROWLARR_INSTALL_SCRIPT = "settings/torrents/install_prowlarr.py"
PROWLARR_UNINSTALL_SCRIPT = "settings/torrents/uninstall_prowlarr.py"

# ---------------------------------------------------------------------
# JSON KEYS
# ---------------------------------------------------------------------

WANTED_LIST_KEY = "WantedList"
LIBRARY_DIR_KEY = "LibraryDir"
EXISTING_LIST_KEY = "ExistingList"
MISSING_LIST_KEY = "MissingList"
FILE_EXTENSIONS_KEY = "FileExtensions"
MAX_DISPLAY_LINES_KEY = "MaxDisplayLines"
PROWLARR_URL_KEY = "ProwlarrUrl"
PROWLARR_CONFIG_FILE_KEY = "ProwlarrConfigFile"
PROWLARR_TIMEOUT_KEY = "ProwlarrTimeout"
MINIMUM_SEEDERS_KEY = "MinimumSeeders"
MINIMUM_SIZE_MB_KEY = "MinimumSizeMB"
MAXIMUM_SIZE_MB_KEY = "MaximumSizeMB"
ALLOWED_QUALITIES_KEY = "AllowedQualities"
KTORRENT_GROUP_KEY = "KTorrentGroup"
DOWNLOAD_DIR_KEY = "DownloadDir"
MOVE_DIR_KEY = "MoveDir"

# ---------------------------------------------------------------------
# PROWLARR SETTINGS
# ---------------------------------------------------------------------

PROWLARR_STATUS_ENDPOINT = "/api/v1/system/status"
PROWLARR_SEARCH_ENDPOINT = "/api/v1/search"

# ---------------------------------------------------------------------
# KTORRENT SETTINGS
# ---------------------------------------------------------------------

KTORRENT_SERVICE = "org.kde.ktorrent"
KTORRENT_CORE_OBJECT = "/core"
KTORRENT_CORE_INTERFACE = "org.ktorrent.core"

KTORRENT_SETTINGS_OBJECT = "/settings"
KTORRENT_SETTINGS_INTERFACE = "org.ktorrent.settings"

# ---------------------------------------------------------------------
# VALIDATION CONFIG
# ---------------------------------------------------------------------

VALIDATION_CONFIG: Dict[str, Any] = {
    "required_job_fields": {
        WANTED_LIST_KEY: str,
        LIBRARY_DIR_KEY: str,
        EXISTING_LIST_KEY: str,
        MISSING_LIST_KEY: str,
        FILE_EXTENSIONS_KEY: list,
        MAX_DISPLAY_LINES_KEY: int,
        PROWLARR_URL_KEY: str,
        PROWLARR_CONFIG_FILE_KEY: str,
        PROWLARR_TIMEOUT_KEY: int,
        MINIMUM_SEEDERS_KEY: int,
        MINIMUM_SIZE_MB_KEY: int,
        MAXIMUM_SIZE_MB_KEY: int,
        ALLOWED_QUALITIES_KEY: list,
        KTORRENT_GROUP_KEY: str,
        DOWNLOAD_DIR_KEY: str,
        MOVE_DIR_KEY: str,
    },
}

# ---------------------------------------------------------------------
# SECONDARY VALIDATION
# ---------------------------------------------------------------------

SECONDARY_VALIDATION: Dict[str, Any] = {}


# ---------------------------------------------------------------------
# USER REQUIREMENTS
# ---------------------------------------------------------------------

REQUIRED_USER = "standard"

# ---------------------------------------------------------------------
# PLAN CONFIG
# ---------------------------------------------------------------------

PLAN_COLUMN_ORDER = [
    WANTED_LIST_KEY,
    LIBRARY_DIR_KEY,
    EXISTING_LIST_KEY,
    MISSING_LIST_KEY,
    FILE_EXTENSIONS_KEY,
    MAX_DISPLAY_LINES_KEY,
    PROWLARR_URL_KEY,
    PROWLARR_CONFIG_FILE_KEY,
    PROWLARR_TIMEOUT_KEY,
    MINIMUM_SEEDERS_KEY,
    MINIMUM_SIZE_MB_KEY,
    MAXIMUM_SIZE_MB_KEY,
    ALLOWED_QUALITIES_KEY,
    KTORRENT_GROUP_KEY,
    DOWNLOAD_DIR_KEY,
    MOVE_DIR_KEY,
]

OPTIONAL_PLAN_COLUMNS: Dict[str, Any] = {}


# ---------------------------------------------------------------------
# DEPENDENCIES
# ---------------------------------------------------------------------

DEPENDENCIES = [
    "ktorrent",
]


# ---------------------------------------------------------------------
# ACTIONS
# ---------------------------------------------------------------------

ACTIONS: Dict[str, Dict[str, Any]] = {
    "_meta": {"title": "Torrent Downloader"},

    "Install Prowlarr": {
        "verb": "install_prowlarr",
        "prompt": "Install Prowlarr? [y/n]: ",
        "execute_state": "INSTALL_PROWLARR",
        "post_state": "MENU_SELECTION",
        "skip_group_select": True,
        "skip_prepare_plan": True,
        "skip_confirm": False,
    },

    "Uninstall Prowlarr": {
        "verb": "uninstall_prowlarr",
        "prompt": "Uninstall Prowlarr? [y/n]: ",
        "execute_state": "UNINSTALL_PROWLARR",
        "post_state": "MENU_SELECTION",
        "skip_group_select": True,
        "skip_prepare_plan": True,
        "skip_confirm": False,
    },

    "Read wanted list": {
        "verb": "read_wanted_list",
        "prompt": "",
        "execute_state": "READ_WANTED_LIST",
        "post_state": "MENU_SELECTION",
        "skip_prepare_plan": False,
        "skip_confirm": True,
    },

    "Generate existing list": {
        "verb": "generate_existing_list",
        "prompt": "",
        "execute_state": "GENERATE_EXISTING_LIST",
        "post_state": "MENU_SELECTION",
        "skip_prepare_plan": False,
        "skip_confirm": True,
    },

    "Find missing files": {
        "verb": "find_missing_files",
        "prompt": "",
        "execute_state": "FIND_MISSING_FILES",
        "post_state": "MENU_SELECTION",
        "skip_prepare_plan": False,
        "skip_confirm": True,
    },

    "Check Prowlarr": {
        "verb": "check_prowlarr",
        "prompt": "",
        "execute_state": "CHECK_PROWLARR",
        "post_state": "MENU_SELECTION",
        "skip_prepare_plan": True,
        "skip_confirm": True,
    },

    "Search torrents": {
        "verb": "search_torrents",
        "prompt": "",
        "execute_state": "SEARCH_TORRENTS",
        "post_state": "MENU_SELECTION",
        "skip_prepare_plan": True,
        "skip_confirm": True,
    },

    "Filter torrents": {
        "verb": "filter_torrents",
        "prompt": "",
        "execute_state": "FILTER_TORRENTS",
        "post_state": "MENU_SELECTION",
        "skip_prepare_plan": True,
        "skip_confirm": True,
    },

    "Select torrents": {
        "verb": "select_torrents",
        "prompt": "",
        "execute_state": "SELECT_TORRENTS",
        "post_state": "MENU_SELECTION",
        "skip_prepare_plan": True,
        "skip_confirm": True,
    },

    "Check KTorrent": {
        "verb": "check_ktorrent",
        "prompt": "",
        "execute_state": "CHECK_KTORRENT",
        "post_state": "MENU_SELECTION",
        "skip_group_select": True,
        "skip_prepare_plan": True,
        "skip_confirm": True,
    },

    "Ensure KTorrent group": {
        "verb": "ensure_ktorrent_group",
        "prompt": "",
        "execute_state": "ENSURE_KTORRENT_GROUP",
        "post_state": "MENU_SELECTION",
        "skip_prepare_plan": True,
        "skip_confirm": True,
    },

    "Prepare download directories": {
        "verb": "prepare_download_directories",
        "prompt": "",
        "execute_state": "PREPARE_DOWNLOAD_DIRECTORIES",
        "post_state": "MENU_SELECTION",
        "skip_prepare_plan": True,
        "skip_confirm": True,
    },

    "Configure KTorrent directories": {
        "verb": "configure_ktorrent_directories",
        "prompt": "",
        "execute_state": "CONFIGURE_KTORRENT_DIRECTORIES",
        "post_state": "MENU_SELECTION",
        "skip_prepare_plan": True,
        "skip_confirm": True,
    },

    "Remove duplicate torrents": {
        "verb": "remove_duplicate_torrents",
        "prompt": "",
        "execute_state": "REMOVE_DUPLICATE_TORRENTS",
        "post_state": "MENU_SELECTION",
        "skip_prepare_plan": True,
        "skip_confirm": True,
    },

    "Submit torrents": {
        "verb": "submit_torrents",
        "prompt": "",
        "execute_state": "SUBMIT_TORRENTS",
        "post_state": "MENU_SELECTION",
        "skip_prepare_plan": True,
        "skip_confirm": True,
    },

    "Run all": {
        "verb": "run_all",
        "prompt": "",
        "execute_state": "RUN_ALL",
        "post_state": "MENU_SELECTION",
        "skip_prepare_plan": False,
        "skip_confirm": True,
    },

    "Show README": {
        "verb": "readme",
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
# INSTALL PROWLARR STEPS
# ---------------------------------------------------------------------

INSTALL_PROWLARR_EXEC = [
    {
        "phase": "exec",
        "fn": run_cmd,
        "args": [
            [
                "sudo",
                "python3",
                PROWLARR_INSTALL_SCRIPT,
            ],
        ],
        "kwargs": {
            "stream": True,
        },
        "result": "prowlarr_installed",
    },
]

# ---------------------------------------------------------------------
# UNINSTALL PROWLARR STEPS
# ---------------------------------------------------------------------

UNINSTALL_PROWLARR_EXEC = [
    {
        "phase": "exec",
        "fn": run_cmd,
        "args": [
            [
                "sudo",
                "python3",
                PROWLARR_UNINSTALL_SCRIPT,
            ],
        ],
        "result": "prowlarr_uninstalled",
    },
]

# ---------------------------------------------------------------------
# READ WANTED LIST STEPS
# ---------------------------------------------------------------------

READ_WANTED_LIST_EXEC = [
    {
        "phase": "exec",
        "fn": read_text_file,
        "args": [
            f"meta.{WANTED_LIST_KEY}",
        ],
        "result": "wanted_titles",
    },
    {
        "phase": "exec",
        "fn": display_text_list,
        "args": [
            "job",
            "ctx.wanted_titles",
            f"meta.{MAX_DISPLAY_LINES_KEY}",
        ],
        "result": "display_wanted_list_result",
    },
]

# ---------------------------------------------------------------------
# GENERATE EXISTING LIST STEPS
# ---------------------------------------------------------------------

GENERATE_EXISTING_LIST_EXEC = [
    {
        "phase": "exec",
        "fn": scan_files,
        "args": [
            f"meta.{LIBRARY_DIR_KEY}",
            f"meta.{FILE_EXTENSIONS_KEY}",
        ],
        "result": "existing_titles",
    },
    {
        "phase": "exec",
        "fn": write_text_file,
        "args": [
            f"meta.{EXISTING_LIST_KEY}",
            "ctx.existing_titles",
        ],
        "result": "existing_list_written",
    },
    {
        "phase": "exec",
        "fn": display_text_list,
        "args": [
            "job",
            "ctx.existing_titles",
            f"meta.{MAX_DISPLAY_LINES_KEY}",
        ],
        "result": "display_existing_list_result",
    },
]

# ---------------------------------------------------------------------
# FIND MISSING FILES STEPS
# ---------------------------------------------------------------------

FIND_MISSING_FILES_EXEC = [
    {
        "phase": "exec",
        "fn": find_missing_items,
        "args": [
            "ctx.wanted_titles",
            "ctx.existing_titles",
        ],
        "result": "missing_titles",
    },
    {
        "phase": "exec",
        "fn": write_text_file,
        "args": [
            f"meta.{MISSING_LIST_KEY}",
            "ctx.missing_titles",
        ],
        "result": "missing_list_written",
    },
    {
        "phase": "exec",
        "fn": display_text_list,
        "args": [
            "Missing files",
            "ctx.missing_titles",
            f"meta.{MAX_DISPLAY_LINES_KEY}",
        ],
        "result": "display_missing_list_result",
    },
]

# ---------------------------------------------------------------------
# CHECK PROWLARR STEPS
# ---------------------------------------------------------------------

CHECK_PROWLARR_EXEC = [
    {
        "phase": "exec",
        "fn": get_prowlarr_api_key,
        "args": [
            f"meta.{PROWLARR_CONFIG_FILE_KEY}",
        ],
        "result": "prowlarr_api_key",
    },
    {
        "phase": "exec",
        "fn": check_prowlarr,
        "args": [
            f"meta.{PROWLARR_URL_KEY}",
            "ctx.prowlarr_api_key",
            f"meta.{PROWLARR_TIMEOUT_KEY}",
            PROWLARR_STATUS_ENDPOINT,
        ],
        "result": "prowlarr_connected",
    },
]

# ---------------------------------------------------------------------
# SEARCH TORRENTS STEPS
# ---------------------------------------------------------------------

SEARCH_TORRENTS_EXEC = [
    {
        "phase": "exec",
        "fn": read_text_file,
        "args": [
            f"meta.{MISSING_LIST_KEY}",
        ],
        "result": "missing_titles",
    },
    {
        "phase": "exec",
        "fn": search_torrents,
        "args": [
            f"meta.{PROWLARR_URL_KEY}",
            "ctx.prowlarr_api_key",
            f"meta.{PROWLARR_TIMEOUT_KEY}",
            PROWLARR_SEARCH_ENDPOINT,
            "ctx.missing_titles",
        ],
        "result": "torrent_results",
    },
    {
        "phase": "exec",
        "fn": display_torrent_results,
        "args": [
            "ctx.torrent_results",
            f"meta.{MAX_DISPLAY_LINES_KEY}",
        ],
        "result": "display_torrent_results_result",
    },
]

# ---------------------------------------------------------------------
# FILTER TORRENTS STEPS
# ---------------------------------------------------------------------

FILTER_TORRENTS_EXEC = [
    {
        "phase": "exec",
        "fn": filter_torrent_results,
        "args": [
            "ctx.torrent_results",
            f"meta.{MINIMUM_SEEDERS_KEY}",
            f"meta.{MINIMUM_SIZE_MB_KEY}",
            f"meta.{MAXIMUM_SIZE_MB_KEY}",
            f"meta.{ALLOWED_QUALITIES_KEY}",
        ],
        "result": "filtered_torrent_results",
    },
    {
        "phase": "exec",
        "fn": display_torrent_results,
        "args": [
            "ctx.filtered_torrent_results",
            f"meta.{MAX_DISPLAY_LINES_KEY}",
        ],
        "result": "display_filtered_results_result",
    },
]

# ---------------------------------------------------------------------
# SELECT TORRENTS STEPS
# ---------------------------------------------------------------------

SELECT_TORRENTS_EXEC = [
    {
        "phase": "exec",
        "fn": select_torrent_results,
        "args": [
            "ctx.filtered_torrent_results",
        ],
        "result": "selected_torrent_results",
    },
    {
        "phase": "exec",
        "fn": display_torrent_results,
        "args": [
            "ctx.selected_torrent_results",
            f"meta.{MAX_DISPLAY_LINES_KEY}",
        ],
        "result": "display_selected_results_result",
    },
]


# ---------------------------------------------------------------------
# CHECK KTORRENT STEPS
# ---------------------------------------------------------------------

CHECK_KTORRENT_EXEC = [
    {
        "phase": "exec",
        "fn": check_ktorrent,
        "args": [
            KTORRENT_SERVICE,
            KTORRENT_CORE_OBJECT,
            KTORRENT_CORE_INTERFACE,
        ],
        "result": "ktorrent_available",
    },
    {
        "phase": "exec",
        "fn": get_ktorrent_groups,
        "args": [
            KTORRENT_SERVICE,
            KTORRENT_CORE_OBJECT,
            KTORRENT_CORE_INTERFACE,
        ],
        "result": "ktorrent_groups",
    },
    {
        "phase": "exec",
        "fn": get_ktorrent_torrents,
        "args": [
            KTORRENT_SERVICE,
            KTORRENT_CORE_OBJECT,
            KTORRENT_CORE_INTERFACE,
        ],
        "result": "ktorrent_torrents",
    },
]

# ---------------------------------------------------------------------
# ENSURE KTORRENT GROUP STEPS
# ---------------------------------------------------------------------

ENSURE_KTORRENT_GROUP_EXEC = [
    {
        "phase": "exec",
        "fn": ensure_ktorrent_group,
        "args": [
            KTORRENT_SERVICE,
            KTORRENT_CORE_OBJECT,
            KTORRENT_CORE_INTERFACE,
            f"meta.{KTORRENT_GROUP_KEY}",
            "ctx.ktorrent_groups",
        ],
        "result": "ktorrent_group_available",
    },
]

# ---------------------------------------------------------------------
# PREPARE DOWNLOAD DIRECTORIES STEPS
# ---------------------------------------------------------------------

PREPARE_DOWNLOAD_DIRECTORIES_EXEC = [
    {
        "phase": "exec",
        "fn": ensure_directory,
        "args": [
            f"meta.{DOWNLOAD_DIR_KEY}",
        ],
        "result": "download_dir",
    },
    {
        "phase": "exec",
        "fn": ensure_directory,
        "args": [
            f"meta.{MOVE_DIR_KEY}",
        ],
        "result": "move_dir",
    },
]

# ---------------------------------------------------------------------
# CONFIGURE KTORRENT DIRECTORIES STEPS
# ---------------------------------------------------------------------

CONFIGURE_KTORRENT_DIRECTORIES_EXEC = [
    {
        "phase": "exec",
        "fn": configure_ktorrent_directories,
        "args": [
            KTORRENT_SERVICE,
            KTORRENT_SETTINGS_OBJECT,
            KTORRENT_SETTINGS_INTERFACE,
            "ctx.download_dir",
            "ctx.move_dir",
        ],
        "result": "ktorrent_directories_configured",
    },
]

# ---------------------------------------------------------------------
# REMOVE DUPLICATE TORRENTS STEPS
# ---------------------------------------------------------------------

REMOVE_DUPLICATE_TORRENTS_EXEC = [
    {
        "phase": "exec",
        "fn": remove_duplicate_torrents,
        "args": [
            "ctx.selected_torrent_results",
            "ctx.ktorrent_torrents",
        ],
        "result": "unique_torrent_results",
    },
    {
        "phase": "exec",
        "fn": display_torrent_results,
        "args": [
            "ctx.unique_torrent_results",
            f"meta.{MAX_DISPLAY_LINES_KEY}",
        ],
        "result": "display_unique_results_result",
    },
]


# ---------------------------------------------------------------------
# SUBMIT TORRENTS STEPS
# ---------------------------------------------------------------------

SUBMIT_TORRENTS_EXEC = [
    {
        "phase": "exec",
        "fn": submit_torrent_results,
        "args": [
            KTORRENT_SERVICE,
            KTORRENT_CORE_OBJECT,
            KTORRENT_CORE_INTERFACE,
            f"meta.{KTORRENT_GROUP_KEY}",
            "ctx.unique_torrent_results",
        ],
        "result": "submitted_torrent_count",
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
    "INSTALL_PROWLARR": {
        "pipeline": [
            *INSTALL_PROWLARR_EXEC,
        ],
        "label": "INSTALL_PROWLARR_COMPLETE",
    },

    "UNINSTALL_PROWLARR": {
        "pipeline": [
            *UNINSTALL_PROWLARR_EXEC,
        ],
        "label": "UNINSTALL_PROWLARR_COMPLETE",
    },

    "READ_WANTED_LIST": {
        "pipeline": [
            *READ_WANTED_LIST_EXEC,
        ],
        "label": "READ_WANTED_LIST_COMPLETE",
    },

    "GENERATE_EXISTING_LIST": {
        "pipeline": [
            *GENERATE_EXISTING_LIST_EXEC,
        ],
        "label": "GENERATE_EXISTING_LIST_COMPLETE",
    },

    "FIND_MISSING_FILES": {
        "pipeline": [
            *READ_WANTED_LIST_EXEC,
            *GENERATE_EXISTING_LIST_EXEC,
            *FIND_MISSING_FILES_EXEC,
        ],
        "label": "FIND_MISSING_FILES_COMPLETE",
    },

    "CHECK_PROWLARR": {
        "pipeline": [
            *CHECK_PROWLARR_EXEC,
        ],
        "label": "CHECK_PROWLARR_COMPLETE",
    },

    "SEARCH_TORRENTS": {
        "pipeline": [
            *CHECK_PROWLARR_EXEC,
            *SEARCH_TORRENTS_EXEC,
        ],
        "label": "SEARCH_TORRENTS_COMPLETE",
    },

    "SELECT_TORRENTS": {
        "pipeline": [
            *CHECK_PROWLARR_EXEC,
            *SEARCH_TORRENTS_EXEC,
            *FILTER_TORRENTS_EXEC,
            *SELECT_TORRENTS_EXEC,
        ],
        "label": "SELECT_TORRENTS_COMPLETE",
    },

    "FILTER_TORRENTS": {
        "pipeline": [
            *CHECK_PROWLARR_EXEC,
            *SEARCH_TORRENTS_EXEC,
            *FILTER_TORRENTS_EXEC,
        ],
        "label": "FILTER_TORRENTS_COMPLETE",
    },

    "CHECK_KTORRENT": {
        "pipeline": [
            *CHECK_KTORRENT_EXEC,
        ],
        "label": "CHECK_KTORRENT_COMPLETE",
    },

    "ENSURE_KTORRENT_GROUP": {
        "pipeline": [
            *CHECK_KTORRENT_EXEC,
            *ENSURE_KTORRENT_GROUP_EXEC,
        ],
        "label": "ENSURE_KTORRENT_GROUP_COMPLETE",
    },

    "PREPARE_DOWNLOAD_DIRECTORIES": {
        "pipeline": [
            *PREPARE_DOWNLOAD_DIRECTORIES_EXEC,
        ],
        "label": "PREPARE_DOWNLOAD_DIRECTORIES_COMPLETE",
    },

    "CONFIGURE_KTORRENT_DIRECTORIES": {
        "pipeline": [
            *CHECK_KTORRENT_EXEC,
            *PREPARE_DOWNLOAD_DIRECTORIES_EXEC,
            *CONFIGURE_KTORRENT_DIRECTORIES_EXEC,
        ],
        "label": "CONFIGURE_KTORRENT_DIRECTORIES_COMPLETE",
    },

    "REMOVE_DUPLICATE_TORRENTS": {
        "pipeline": [
            *CHECK_PROWLARR_EXEC,
            *SEARCH_TORRENTS_EXEC,
            *FILTER_TORRENTS_EXEC,
            *SELECT_TORRENTS_EXEC,
            *CHECK_KTORRENT_EXEC,
            *REMOVE_DUPLICATE_TORRENTS_EXEC,
        ],
        "label": "REMOVE_DUPLICATE_TORRENTS_COMPLETE",
    },

    "SUBMIT_TORRENTS": {
        "pipeline": [
            *CHECK_PROWLARR_EXEC,
            *SEARCH_TORRENTS_EXEC,
            *FILTER_TORRENTS_EXEC,
            *SELECT_TORRENTS_EXEC,
            *CHECK_KTORRENT_EXEC,
            *REMOVE_DUPLICATE_TORRENTS_EXEC,
            *ENSURE_KTORRENT_GROUP_EXEC,
            *PREPARE_DOWNLOAD_DIRECTORIES_EXEC,
            *CONFIGURE_KTORRENT_DIRECTORIES_EXEC,
            *SUBMIT_TORRENTS_EXEC,
        ],
        "label": "SUBMIT_TORRENTS_COMPLETE",
    },

    "SHOW_README": {
        "pipeline": [
            *SHOW_README_EXEC,
        ],
        "label": "DONE",
    },
    
    "RUN_ALL": {
        "pipeline": [
            *READ_WANTED_LIST_EXEC,
            *GENERATE_EXISTING_LIST_EXEC,
            *FIND_MISSING_FILES_EXEC,
            *CHECK_PROWLARR_EXEC,
            *SEARCH_TORRENTS_EXEC,
            *FILTER_TORRENTS_EXEC,
            *SELECT_TORRENTS_EXEC,
            *CHECK_KTORRENT_EXEC,
            *REMOVE_DUPLICATE_TORRENTS_EXEC,
            *ENSURE_KTORRENT_GROUP_EXEC,
            *PREPARE_DOWNLOAD_DIRECTORIES_EXEC,
            *CONFIGURE_KTORRENT_DIRECTORIES_EXEC,
            *SUBMIT_TORRENTS_EXEC,
        ],
        "label": "RUN_ALL_COMPLETE",
    },

    "SHOW_CONFIG_DOC": {
        "pipeline": [
            *SHOW_CONFIG_DOC_EXEC,
        ],
        "label": "DONE",
    },
}
