# modules/torrent_utils.py
from __future__ import annotations

from modules.display_utils import print_dict_table


# ---------------------------------------------------------------------
# DISPLAY TORRENT RESULTS
# ---------------------------------------------------------------------

def display_torrent_results(
    results: dict[str, list[dict]],
    max_lines: int,
) -> bool:
    """Display torrent search results for each title."""
    for title, items in results.items():
        if not items:
            print(f"[INFO] No results found: {title}")
            continue
        rows = [
            {
                "Title": item.get("title", ""),
                "Indexer": item.get("indexer", ""),
                "Size (GB)": round(item.get("size", 0) / 1024**3, 2),
                "Seeders": item.get("seeders", 0),
                "Leechers": item.get("leechers", 0),
            }
            for item in items[:max_lines]
        ]
        print_dict_table(
            rows,
            ["Title", "Indexer", "Size (GB)", "Seeders", "Leechers"],
            title,
        )
        print(f"[INFO] Showing {len(rows)} of {len(items)} results.")
    return True

# ---------------------------------------------------------------------
# FILTER TORRENT RESULTS
# ---------------------------------------------------------------------

def filter_torrent_results(
    results: dict[str, list[dict]],
    minimum_seeders: int,
    minimum_size_mb: int,
    maximum_size_mb: int,
    allowed_qualities: list[str],
) -> dict[str, list[dict]]:
    """Filter torrent results using configured criteria."""
    if results is None:
        raise RuntimeError("No torrent search results available.")
    filtered_results = {}
    print("[INFO] Filtering torrent results.")
    for title, items in results.items():
        print(f"[INFO] Filtering: {title}")
        filtered = []
        for item in items:
            name = item.get("title", "").casefold()
            seeders = item.get("seeders") or 0
            size_mb = (item.get("size") or 0) / 1024**2
            if seeders < minimum_seeders:
                continue
            if size_mb < minimum_size_mb:
                continue
            if size_mb > maximum_size_mb:
                continue
            if not any(quality.casefold() in name for quality in allowed_qualities):
                continue
            filtered.append(item)
        filtered_results[title] = filtered
        print(f"[INFO] Results before filtering: {len(items)}")
        print(f"[INFO] Results after filtering: {len(filtered)}")
    print("[OK] Torrent filtering complete.")
    return filtered_results

# ---------------------------------------------------------------------
# SELECT TORRENTS
# ---------------------------------------------------------------------

def select_torrent_results(
    results: dict[str, list[dict]],
) -> dict[str, list[dict]]:
    """Select one eligible result for each requested title."""
    if results is None:
        raise RuntimeError("No filtered torrent results available.")
    selected_results = {}
    print("[INFO] Selecting torrent results.")
    for title, items in results.items():
        print(f"[INFO] Selecting: {title}")
        if not items:
            print(f"[INFO] No suitable results: {title}")
            selected_results[title] = []
            continue
        selected = items[0]
        selected_results[title] = [selected]
        print(f"[OK] Selected: {selected.get('title', '')}")
    print("[OK] Torrent selection complete.")
    return selected_results

# ---------------------------------------------------------------------
# REMOVE DUPLICATE TORRENTS
# ---------------------------------------------------------------------

def remove_duplicate_torrents(
    results: dict[str, list[dict]],
    existing_hashes: list[str],
) -> dict[str, list[dict]]:
    """Exclude torrents already registered with the download client."""
    if results is None or existing_hashes is None:
        raise RuntimeError("Torrent results or existing hashes unavailable.")
    registered_hashes = {
        value.strip().casefold()
        for value in existing_hashes
    }
    unique_results = {}
    print("[INFO] Checking for duplicate torrents.")
    for title, items in results.items():
        unique_results[title] = []
        for item in items:
            info_hash = str(item.get("infoHash") or "").strip().casefold()
            if not info_hash:
                print(f"[WARNING] Missing info hash: {item.get('title', title)}")
                continue
            if info_hash in registered_hashes:
                print(f"[INFO] Skipping duplicate: {item.get('title', title)}")
                continue
            unique_results[title].append(item)
            registered_hashes.add(info_hash)
            print(f"[OK] Unique torrent: {item.get('title', title)}")
    print("[OK] Duplicate torrent check complete.")
    return unique_results