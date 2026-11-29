# modules/prowlarr_client_utils.py
from __future__ import annotations

import json
import xml.etree.ElementTree as ET

from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from modules.system_utils import expand_path


# ---------------------------------------------------------------------
# PROWLARR API KEY
# ---------------------------------------------------------------------

def get_prowlarr_api_key(config_file: str) -> str:
    """Retrieve the API key from the Prowlarr configuration."""
    path = expand_path(config_file)
    print(f"[INFO] Reading Prowlarr configuration: {path}")
    root = ET.parse(path).getroot()
    api_key = root.findtext("ApiKey")
    if not api_key or not api_key.strip():
        raise RuntimeError("Prowlarr API key not found.")
    print("[OK] Prowlarr API key retrieved.")
    return api_key.strip()


# ---------------------------------------------------------------------
# PROWLARR CONNECTION
# ---------------------------------------------------------------------

def check_prowlarr(
    url: str,
    api_key: str,
    timeout: int,
    endpoint: str,
) -> bool:
    """Check the Prowlarr API connection."""
    print(f"[INFO] Checking Prowlarr: {url}")
    request_url = f"{url.rstrip('/')}/{endpoint.lstrip('/')}"
    print(f"[INFO] Connecting to: {request_url}")
    request = Request(
        request_url,
        headers={
            "X-Api-Key": api_key,
            "Accept": "application/json",
        },
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            status = json.load(response)
    except HTTPError as exc:
        raise RuntimeError(f"Prowlarr HTTP error: {exc.code}") from exc
    except (URLError, TimeoutError) as exc:
        raise RuntimeError(f"Prowlarr connection failed: {exc}") from exc
    if not isinstance(status, dict) or not status.get("version"):
        raise RuntimeError("Invalid Prowlarr status response.")
    print("[OK] Prowlarr connection successful.")
    print(f"[INFO] Version: {status.get('version')}")
    print(f"[INFO] Branch: {status.get('branch')}")
    print(f"[INFO] Operating system: {status.get('osName')}")
    return True


# ---------------------------------------------------------------------
# PROWLARR SEARCH
# ---------------------------------------------------------------------

def search_torrents(
    url: str,
    api_key: str,
    timeout: int,
    endpoint: str,
    titles: list[str],
) -> dict[str, list[dict]]:
    """Search Prowlarr for each requested title."""
    results = {}
    print(f"[INFO] Searching for {len(titles)} missing titles.")
    for title in titles:
        print(f"[INFO] Searching: {title}")
        params = urlencode({
            "query": title,
            "type": "search",
            "indexerIds": -2,
        })
        request_url = f"{url.rstrip('/')}/{endpoint.lstrip('/')}?{params}"
        print(f"[INFO] Search URL: {request_url}")
        request = Request(
            request_url,
            headers={
                "X-Api-Key": api_key,
                "Accept": "application/json",
            },
        )
        try:
            with urlopen(request, timeout=timeout) as response:
                items = json.load(response)
        except HTTPError as exc:
            error_body = exc.read().decode("utf-8", errors="replace")
            print(f"[ERROR] Prowlarr HTTP status: {exc.code}")
            print(f"[ERROR] Prowlarr response: {error_body}")
            raise RuntimeError(f"Prowlarr search failed: HTTP {exc.code}") from exc
        except (URLError, TimeoutError) as exc:
            raise RuntimeError(f"Prowlarr search failed: {exc}") from exc
        if not isinstance(items, list):
            raise RuntimeError(f"Invalid search response: {title}")
        results[title] = items
        print(f"[OK] Found {len(items)} results for: {title}")
    print("[OK] Prowlarr search complete.")
    return results

