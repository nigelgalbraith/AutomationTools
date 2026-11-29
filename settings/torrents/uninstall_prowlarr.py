#!/usr/bin/env python3
from __future__ import annotations

import os
import shutil
import subprocess

from pathlib import Path


# ---------------------------------------------------------------------
# SETTINGS
# ---------------------------------------------------------------------

INSTALL_DIR = Path("/opt/Prowlarr")
DATA_DIR = Path("/var/lib/prowlarr")

SERVICE_PATH = Path("/etc/systemd/system/prowlarr.service")
SERVICE_NAME = "prowlarr"


# ---------------------------------------------------------------------
# COMMAND EXECUTION
# ---------------------------------------------------------------------

def run_cmd(cmd: list[str]) -> None:
    """Execute a system command."""
    print(f"[CMD] {' '.join(cmd)}", flush=True)
    subprocess.run(cmd, check=True)


# ---------------------------------------------------------------------
# REMOVE SYSTEMD SERVICE
# ---------------------------------------------------------------------

def remove_service(
    service_path: Path,
    service_name: str,
) -> None:
    """Stop, disable and remove a systemd service."""
    print(f"[INFO] Checking service: {service_name}")
    if not service_path.is_file():
        print(f"[INFO] Service not installed: {service_name}")
        return
    print(f"[INFO] Stopping and disabling service: {service_name}")
    run_cmd([
        "systemctl",
        "disable",
        "--now",
        service_name,
    ])
    print(f"[INFO] Removing service file: {service_path}")
    service_path.unlink()
    print("[INFO] Reloading systemd configuration...")
    run_cmd(["systemctl", "daemon-reload"])
    print(f"[OK] Service removed: {service_name}")


# ---------------------------------------------------------------------
# REMOVE INSTALLATION
# ---------------------------------------------------------------------

def remove_installation(install_dir: Path) -> None:
    """Remove an application installation directory."""
    print(f"[INFO] Checking installation directory: {install_dir}")
    if not install_dir.is_dir():
        print(f"[INFO] Installation directory not found: {install_dir}")
        return
    print(f"[INFO] Removing installation directory: {install_dir}")
    shutil.rmtree(install_dir)
    print(f"[OK] Installation directory removed: {install_dir}")


# ---------------------------------------------------------------------
# PRESERVE APPLICATION DATA
# ---------------------------------------------------------------------

def preserve_application_data(data_dir: Path) -> None:
    """Report the location of preserved application data."""
    print(f"[INFO] Checking application data directory: {data_dir}")
    if data_dir.is_dir():
        print(f"[OK] Application data preserved: {data_dir}")
    else:
        print(f"[INFO] Application data directory not found: {data_dir}")


# ---------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------

def main() -> int:
    """Uninstall Prowlarr while preserving its configuration."""
    print("============================================================")
    print("PROWLARR UNINSTALLATION")
    print("============================================================")
    if os.geteuid() != 0:
        print("[ERROR] Run this script using sudo.")
        return 1
    try:
        remove_service(
            SERVICE_PATH,
            SERVICE_NAME,
        )
        remove_installation(
            INSTALL_DIR,
        )
        preserve_application_data(
            DATA_DIR,
        )
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"[ERROR] {exc}")
        return 1
    print("============================================================")
    print("[OK] Prowlarr uninstallation complete.")
    print("============================================================")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())