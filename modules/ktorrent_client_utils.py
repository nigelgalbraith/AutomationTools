import os
import shlex
import subprocess
import tempfile
import time
import urllib.request

from urllib.error import URLError, HTTPError
from modules.system_utils import expand_path


# ---------------------------------------------------------------------
# NO REDIRECT HANDLER
# ---------------------------------------------------------------------
class NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

_opener = urllib.request.build_opener(NoRedirectHandler)

# ---------------------------------------------------------------------
# DBUS COMMUNICATION
# ---------------------------------------------------------------------

def call_ktorrent(
    service: str,
    object_path: str,
    interface: str,
    method: str,
    signature: str = "",
    arguments: list[str] | None = None,
) -> str:
    """Execute a KTorrent D-Bus method."""
    command = [
        "busctl",
        "--user",
        "call",
        service,
        object_path,
        interface,
        method,
    ]
    if signature:
        command.append(signature)
    if arguments:
        command.extend(arguments)
    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


# ---------------------------------------------------------------------
# CHECK KTORRENT
# ---------------------------------------------------------------------

def check_ktorrent(
    service: str,
    object_path: str,
    interface: str,
) -> bool:
    """Ensure KTorrent is running and available."""
    print("[INFO] Checking KTorrent connection.")
    try:
        call_ktorrent(service, object_path, interface, "groups")
    except subprocess.CalledProcessError:
        print("[INFO] Starting KTorrent.")
        try:
            subprocess.Popen(
                ["ktorrent"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True,
            )
        except OSError as error:
            raise RuntimeError(
                f"Failed to start KTorrent: {error}"
            ) from error
        print("[INFO] Waiting for KTorrent connection.")
        deadline = time.monotonic() + 15
        while True:
            try:
                call_ktorrent(service, object_path, interface, "groups")
                break
            except subprocess.CalledProcessError as error:
                if time.monotonic() >= deadline:
                    raise RuntimeError(
                        f"KTorrent connection failed: {error.stderr.strip()}"
                    ) from error
                time.sleep(0.5)
    print("[OK] KTorrent is available.")
    return True


# ---------------------------------------------------------------------
# GET KTORRENT GROUPS
# ---------------------------------------------------------------------

def get_ktorrent_groups(
    service: str,
    object_path: str,
    interface: str,
) -> list[str]:
    """Retrieve existing KTorrent groups."""
    print("[INFO] Retrieving KTorrent groups.")
    response = call_ktorrent(
        service,
        object_path,
        interface,
        "groups",
    )
    groups = shlex.split(response)[2:]
    for group in groups:
        print(f"[INFO] Group: {group}")
    print(f"[OK] Found {len(groups)} KTorrent groups.")
    return groups


# ---------------------------------------------------------------------
# GET KTORRENT TORRENTS
# ---------------------------------------------------------------------

def get_ktorrent_torrents(
    service: str,
    object_path: str,
    interface: str,
) -> list[str]:
    """Retrieve registered KTorrent info hashes."""
    print("[INFO] Retrieving KTorrent torrents.")
    response = call_ktorrent(
        service,
        object_path,
        interface,
        "torrents",
    )
    torrents = shlex.split(response)[2:]
    for torrent in torrents:
        print(f"[INFO] Torrent: {torrent}")
    print(f"[OK] Found {len(torrents)} KTorrent torrents.")
    return torrents

# ---------------------------------------------------------------------
# ENSURE KTORRENT GROUP
# ---------------------------------------------------------------------

def ensure_ktorrent_group(
    service: str,
    object_path: str,
    interface: str,
    group: str,
    existing_groups: list[str],
) -> bool:
    """Ensure the requested KTorrent group exists."""
    print(f"[INFO] Checking KTorrent group: {group}")
    if group in existing_groups:
        print(f"[OK] KTorrent group already exists: {group}")
        return True
    print(f"[INFO] Creating KTorrent group: {group}")
    response = call_ktorrent(
        service,
        object_path,
        interface,
        "addGroup",
        "s",
        [group],
    )
    if response != "b true":
        raise RuntimeError(f"Failed to create KTorrent group: {group}")
    print(f"[OK] KTorrent group created: {group}")
    return True

# ---------------------------------------------------------------------
# CONFIGURE KTORRENT DIRECTORIES
# ---------------------------------------------------------------------

def configure_ktorrent_directories(
    service: str,
    object_path: str,
    interface: str,
    download_dir: str,
    move_dir: str,
) -> bool:
    """Configure KTorrent download and completion directories."""
    download_dir = str(expand_path(download_dir))
    move_dir = str(expand_path(move_dir))
    print("[INFO] Configuring KTorrent directories.")
    print(f"[INFO] Download directory: {download_dir}")
    call_ktorrent(service, object_path, interface, "setSaveDir", "s", [download_dir])
    call_ktorrent(service, object_path, interface, "setUseSaveDir", "b", ["true"])
    print(f"[INFO] Completion directory: {move_dir}")
    call_ktorrent(service, object_path, interface, "setCompletedDir", "s", [move_dir])
    call_ktorrent(service, object_path, interface, "setUseCompletedDir", "b", ["true"])
    print("[INFO] Applying KTorrent settings.")
    call_ktorrent(service, object_path, interface, "apply")
    print("[OK] KTorrent directory settings applied.")
    return True


def load_ktorrent_torrent(
    service: str,
    object_path: str,
    interface: str,
    torrent_url: str,
    group: str,
) -> bool:
    """Retrieve and load a torrent file (or magnet redirect) into KTorrent."""
    if not torrent_url:
        raise RuntimeError("Torrent URL is missing.")
    if not group:
        raise RuntimeError("KTorrent group is missing.")

    temporary_file = None
    try:
        # Already a magnet: pass directly
        if torrent_url.startswith("magnet:"):
            pass  # will be handled below

        elif torrent_url.startswith(("http://", "https://")):
            print("[INFO] Retrieving remote torrent file.")
            request = urllib.request.Request(torrent_url)
            try:
                with _opener.open(request, timeout=30) as response:
                    data = response.read()
                # Normal 200: must be torrent file
                if not data.startswith(b"d") or not data.endswith(b"e"):
                    print("[ERROR] Invalid torrent file metadata.")
                    return False
                with tempfile.NamedTemporaryFile(
                    suffix=".torrent", delete=False
                ) as file:
                    file.write(data)
                    temporary_file = file.name
                torrent_url = temporary_file
            except HTTPError as error:
                # 301/302/303/307/308: check whether Location is a magnet
                if error.code in (301, 302, 303, 307, 308):
                    location = error.headers.get("Location", "")
                    if location.startswith("magnet:"):
                        print("[INFO] Redirected to magnet link.")
                        torrent_url = location
                    else:
                        print(f"[ERROR] Redirect target is not magnet: {location[:80]}")
                        return False
                else:
                    raise

        else:
            # Local file path
            torrent_url = str(expand_path(torrent_url))
            if not os.path.isfile(torrent_url):
                print("[ERROR] Torrent file does not exist.")
                return False

        existing = set(get_ktorrent_torrents(service, object_path, interface))
        print(f"[INFO] Loading torrent into group: {group}")
        call_ktorrent(
            service, object_path, interface,
            "loadSilently", "ss", [torrent_url, group],
        )

        # magnet: KTorrent gets metadata asynchronously, list diff is unreliable
        if torrent_url.startswith("magnet:"):
            print("[OK] Magnet link submitted to KTorrent.")
            return True

        # Local/remote .torrent file: verify list diff
        for _ in range(10):
            time.sleep(1)
            response = call_ktorrent(service, object_path, interface, "torrents")
            current = set(shlex.split(response)[2:])
            if current - existing:
                print("[OK] Torrent registered in KTorrent.")
                return True
        print("[ERROR] KTorrent did not register a new torrent.")
        return False

    except subprocess.CalledProcessError as error:
        print(f"[ERROR] D-Bus call failed: {error.stderr.strip()}")
        return False
    except OSError as error:
        print(f"[ERROR] Torrent file operation failed: {error.strerror}")
        return False
    finally:
        if temporary_file and os.path.isfile(temporary_file):
            os.remove(temporary_file)
# ---------------------------------------------------------------------
# SUBMIT TORRENTS
# ---------------------------------------------------------------------

def submit_torrent_results(
    service: str,
    object_path: str,
    interface: str,
    group: str,
    results: dict[str, list[dict]],
) -> int:
    """Attempt magnet loading followed by torrent file loading."""
    if results is None:
        raise RuntimeError("Torrent results unavailable.")
    submitted = 0
    failed = 0
    print("[INFO] Submitting torrent results.")
    for title, items in results.items():
        for item in items:
            loaded = False
            magnet_url = item.get("magnetUrl")
            download_url = item.get("downloadUrl")
            print(f"[INFO] Submitting: {title}")
            if magnet_url:
                print("[INFO] Attempting magnet link.")
                loaded = load_ktorrent_torrent(
                    service,
                    object_path,
                    interface,
                    magnet_url,
                    group,
                )
            if not loaded and download_url:
                print("[INFO] Attempting torrent file.")
                loaded = load_ktorrent_torrent(
                    service,
                    object_path,
                    interface,
                    download_url,
                    group,
                )
            if loaded:
                submitted += 1
                print(f"[OK] Loaded: {title}")
            else:
                failed += 1
                print(f"[ERROR] Failed to load: {title}")
    print(f"[INFO] Torrents registered: {submitted}")
    print(f"[INFO] Torrents failed: {failed}")
    if failed:
        raise RuntimeError(f"Failed to register {failed} torrent(s).")
    return submitted