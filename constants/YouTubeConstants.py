# constants/YouTubeConstants.py
from __future__ import annotations

from typing import Dict, Any

from modules.browser_utils import open_browser
from modules.display_utils import display_config_doc
from modules.ytdlp_utils import (
    install_yt_dlp,
    run_yt_dlp,
)


# ---------------------------------------------------------------------
# CONFIG PATHS
# ---------------------------------------------------------------------

CONFIG_PATH = "config/YouTube.json"
TOOL_TYPE = "YouTube"
CONFIG_DOC = "doc/YouTubeDoc.json"


# ---------------------------------------------------------------------
# JSON KEYS
# ---------------------------------------------------------------------

PLAYLIST_URL_KEY = "playlist_url"
DOWNLOAD_PATH_KEY = "download_path"
FORMAT_KEY = "format"


# ---------------------------------------------------------------------
# BROWSER SETTINGS
# ---------------------------------------------------------------------

BROWSER = "firefox"
YOUTUBE_URL = "https://www.youtube.com"


# ---------------------------------------------------------------------
# VALIDATION CONFIG
# ---------------------------------------------------------------------

VALIDATION_CONFIG: Dict[str, Any] = {
    "required_job_fields": {
        PLAYLIST_URL_KEY: str,
        DOWNLOAD_PATH_KEY: str,
        FORMAT_KEY: str,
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
    PLAYLIST_URL_KEY,
    DOWNLOAD_PATH_KEY,
    FORMAT_KEY,
]

OPTIONAL_PLAN_COLUMNS: Dict[str, Any] = {}


# ---------------------------------------------------------------------
# DEPENDENCIES
# ---------------------------------------------------------------------

DEPENDENCIES = ["firefox-esr", "ffmpeg", "wget"]


# ---------------------------------------------------------------------
# ACTIONS
# ---------------------------------------------------------------------

ACTIONS: Dict[str, Dict[str, Any]] = {
    "_meta": {"title": "YouTube Downloader"},

    "Install / Update yt-dlp": {
        "verb": "install_ytdlp",
        "prompt": "Install or update yt-dlp to the latest version? [y/n]: ",
        "execute_state": "INSTALL_YTDLP",
        "post_state": "MENU_SELECTION",
        "skip_group_select": True,
        "skip_prepare_plan": True,
        "skip_confirm": False,
    },

    "Open YouTube / Login": {
        "verb": "open_youtube",
        "prompt": "Open YouTube in Firefox to check/login to your account? [y/n]: ",
        "execute_state": "OPEN_YOUTUBE",
        "post_state": "MENU_SELECTION",
        "skip_group_select": True,
        "skip_prepare_plan": True,
        "skip_confirm": False,
    },

    "Download playlist": {
        "verb": "download_playlist",
        "prompt": "Download YouTube playlist? [y/n]: ",
        "execute_state": "DOWNLOAD_PLAYLIST",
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
# INSTALL / UPDATE YT-DLP STEPS
# ---------------------------------------------------------------------

INSTALL_YTDLP_EXEC = [
    {
        "phase": "exec",
        "fn": install_yt_dlp,
        "args": [],
        "result": "installed",
    },
]


# ---------------------------------------------------------------------
# OPEN YOUTUBE STEPS
# ---------------------------------------------------------------------

OPEN_YOUTUBE_EXEC = [
    {
        "phase": "exec",
        "fn": open_browser,
        "args": [
            BROWSER,
            YOUTUBE_URL,
        ],
        "result": "browser_opened",
    },
]


# ---------------------------------------------------------------------
# DOWNLOAD PLAYLIST STEPS
# ---------------------------------------------------------------------

DOWNLOAD_PLAYLIST_EXEC = [
    {
        "phase": "exec",
        "fn": run_yt_dlp,
        "args": [
            f"meta.{PLAYLIST_URL_KEY}",
            f"meta.{DOWNLOAD_PATH_KEY}",
            f"meta.{FORMAT_KEY}",
            BROWSER,
        ],
        "result": "download_complete",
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
    "INSTALL_YTDLP": {
        "pipeline": [
            *INSTALL_YTDLP_EXEC,
        ],
        "label": "INSTALL_YTDLP_COMPLETE",
    },
    "OPEN_YOUTUBE": {
        "pipeline": [
            *OPEN_YOUTUBE_EXEC,
        ],
        "label": "OPEN_YOUTUBE_COMPLETE",
    },
    "DOWNLOAD_PLAYLIST": {
        "pipeline": [
            *DOWNLOAD_PLAYLIST_EXEC,
        ],
        "label": "DOWNLOAD_PLAYLIST_COMPLETE",
    },
    "SHOW_CONFIG_DOC": {
        "pipeline": [
            *SHOW_CONFIG_DOC_EXEC,
        ],
        "label": "DONE",
    },
}