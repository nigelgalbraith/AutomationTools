#!/usr/bin/env python3
from __future__ import annotations

import os
import pwd
import grp
import subprocess

from pathlib import Path
from tempfile import TemporaryDirectory


# ---------------------------------------------------------------------
# SETTINGS
# ---------------------------------------------------------------------

PROWLARR_USER = "prowlarr"
PROWLARR_GROUP = "prowlarr"

INSTALL_DIR = Path("/opt/Prowlarr")
DATA_DIR = Path("/var/lib/prowlarr")

SERVICE_SRC = Path(__file__).resolve().parent / "prowlarr.service"
SERVICE_DST = Path("/etc/systemd/system/prowlarr.service")
SERVICE_NAME = "prowlarr"

EXECUTABLE_NAME = "Prowlarr"
ARCHIVE_NAME = "Prowlarr.tar.gz"
ARCHIVE_DIR = "Prowlarr"

WEB_URL = "http://localhost:9696"

DOWNLOAD_URL = (
    "https://prowlarr.servarr.com/v1/update/master/updatefile"
    "?os=linux&runtime=netcore&arch={arch}"
)

ARCHITECTURES = {
    "amd64": "x64",
    "arm64": "arm64",
    "armhf": "arm",
}

DEPENDENCIES = [
    "curl",
    "sqlite3",
    "ca-certificates",
]

# ---------------------------------------------------------------------
# COMMAND EXECUTION
# ---------------------------------------------------------------------

def run_cmd(cmd: list[str]) -> None:
    """Execute a system command."""
    print(f"[CMD] {' '.join(cmd)}", flush=True)
    subprocess.run(cmd, check=True)


# ---------------------------------------------------------------------
# INSTALL DEPENDENCIES
# ---------------------------------------------------------------------

def install_dependencies(dependencies: list[str]) -> None:
    """Install required Debian packages."""
    print("[INFO] Updating package lists...")
    run_cmd(["apt-get", "update"])
    print("[INFO] Installing required dependencies...")
    run_cmd(["apt-get", "install", "-y", *dependencies])
    print("[OK] Dependencies installed.")


# ---------------------------------------------------------------------
# SYSTEM ARCHITECTURE
# ---------------------------------------------------------------------

def get_architecture(architectures: dict[str, str]) -> str:
    """Return the supported application architecture."""
    print("[INFO] Detecting system architecture...")
    architecture = subprocess.check_output(
        ["dpkg", "--print-architecture"],
        text=True,
    ).strip()
    if architecture not in architectures:
        raise RuntimeError(f"Unsupported architecture: {architecture}")
    result = architectures[architecture]
    print(f"[OK] System architecture: {architecture} ({result})")
    return result


# ---------------------------------------------------------------------
# SERVICE ACCOUNT
# ---------------------------------------------------------------------

def create_service_account(
    user: str,
    group: str,
    data_dir: Path,
) -> None:
    """Create the system user and group if required."""
    print(f"[INFO] Checking system group: {group}")
    try:
        grp.getgrnam(group)
        print(f"[INFO] Group already exists: {group}")
    except KeyError:
        print(f"[INFO] Creating system group: {group}")
        run_cmd([
            "groupadd",
            "--system",
            group,
        ])
        print(f"[OK] Group created: {group}")
    print(f"[INFO] Checking system user: {user}")
    try:
        pwd.getpwnam(user)
        print(f"[INFO] User already exists: {user}")
    except KeyError:
        print(f"[INFO] Creating system user: {user}")
        run_cmd([
            "useradd",
            "--system",
            "--gid", group,
            "--home-dir", str(data_dir),
            "--shell", "/usr/sbin/nologin",
            user,
        ])
        print(f"[OK] User created: {user}")


# ---------------------------------------------------------------------
# DOWNLOAD AND INSTALL PROWLARR
# ---------------------------------------------------------------------

def install_prowlarr(
    install_dir: Path,
    executable_name: str,
    download_url: str,
    architecture: str,
    archive_name: str,
    archive_dir: str,
) -> None:
    """Download and install Prowlarr if required."""
    executable = install_dir / executable_name
    print(f"[INFO] Checking installation: {executable}")
    if executable.is_file():
        print("[INFO] Prowlarr is already installed.")
        return
    url = download_url.format(arch=architecture)
    with TemporaryDirectory() as temp_dir:
        archive = Path(temp_dir) / archive_name
        source_dir = Path(temp_dir) / archive_dir
        print("[INFO] Downloading Prowlarr...")
        run_cmd([
            "curl",
            "--fail",
            "--location",
            "--progress-bar",
            "--output", str(archive),
            url,
        ])
        print("[OK] Download complete.")
        print("[INFO] Extracting installation archive...")
        run_cmd(["tar", "-xzf", str(archive), "-C", temp_dir])
        if not (source_dir / executable_name).is_file():
            raise RuntimeError("Prowlarr executable not found in archive.")
        print("[OK] Archive extracted.")
        print(f"[INFO] Creating installation directory: {install_dir}")
        run_cmd(["mkdir", "-p", str(install_dir)])
        print("[INFO] Copying application files...")
        run_cmd([
            "cp",
            "-a",
            f"{source_dir}/.",
            str(install_dir),
        ])
    print("[OK] Prowlarr application installed.")


# ---------------------------------------------------------------------
# DIRECTORY PERMISSIONS
# ---------------------------------------------------------------------

def configure_permissions(
    install_dir: Path,
    data_dir: Path,
    user: str,
    group: str,
) -> None:
    """Configure installation and data directory permissions."""
    owner = f"{user}:{group}"
    print(f"[INFO] Creating data directory: {data_dir}")
    run_cmd(["mkdir", "-p", str(data_dir)])
    print(f"[INFO] Configuring installation ownership: {owner}")
    run_cmd([
        "chown",
        "-R",
        owner,
        str(install_dir),
    ])
    print(f"[INFO] Configuring data directory ownership: {owner}")
    run_cmd([
        "chown",
        owner,
        str(data_dir),
    ])
    print("[OK] Directory permissions configured.")


# ---------------------------------------------------------------------
# SYSTEMD SERVICE
# ---------------------------------------------------------------------

def install_service(
    service_src: Path,
    service_dst: Path,
    service_name: str,
) -> None:
    """Install and enable a systemd service."""
    print(f"[INFO] Installing service file: {service_dst}")
    run_cmd([
        "install",
        "-m", "644",
        str(service_src),
        str(service_dst),
    ])
    print("[INFO] Reloading systemd configuration...")
    run_cmd(["systemctl", "daemon-reload"])
    print(f"[INFO] Enabling and starting service: {service_name}")
    run_cmd(["systemctl", "enable", "--now", service_name])
    print(f"[INFO] Checking service status: {service_name}")
    run_cmd(["systemctl", "is-active", service_name])
    print(f"[OK] Service installed and running: {service_name}")


# ---------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------

def main() -> int:
    """Install and configure Prowlarr."""
    print("============================================================")
    print("PROWLARR INSTALLATION")
    print("============================================================")
    if os.geteuid() != 0:
        print("[ERROR] Run this script using sudo.")
        return 1
    if not SERVICE_SRC.is_file():
        print(f"[ERROR] Service file not found: {SERVICE_SRC}")
        return 1
    try:
        architecture = get_architecture(ARCHITECTURES)
        install_dependencies(DEPENDENCIES)
        create_service_account(
            PROWLARR_USER,
            PROWLARR_GROUP,
            DATA_DIR,
        )
        install_prowlarr(
            INSTALL_DIR,
            EXECUTABLE_NAME,
            DOWNLOAD_URL,
            architecture,
            ARCHIVE_NAME,
            ARCHIVE_DIR,
        )
        configure_permissions(
            INSTALL_DIR,
            DATA_DIR,
            PROWLARR_USER,
            PROWLARR_GROUP,
        )
        install_service(
            SERVICE_SRC,
            SERVICE_DST,
            SERVICE_NAME,
        )
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"[ERROR] {exc}")
        return 1
    print("============================================================")
    print("[OK] Prowlarr installation complete.")
    print(f"[INFO] Web interface: {WEB_URL}")
    print("============================================================")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())