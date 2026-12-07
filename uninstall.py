#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uninstall.py - Unified Uninstaller & Cleaner for Freenove NAS Kit (FNK0109)

Features:
  1. Clean log files only (Code/Logs/) with double-confirmation safety.
  2. Clean setup_web.py web monitor service and Nginx reverse proxy.
  3. Complete clean (all services, proxy, caches, and logs).

Usage:
  sudo python3 uninstall.py               # Interactive menu
  sudo python3 uninstall.py --logs-only   # Non-interactive clean logs only
  sudo python3 uninstall.py --web         # Non-interactive clean web service
  sudo python3 uninstall.py --all         # Non-interactive clean everything
"""

import os
import sys
import shutil
import subprocess
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CODE_DIR = os.path.join(BASE_DIR, "Code")
LOGS_DIR = os.path.join(CODE_DIR, "Logs")

# Expansion Service Constants
EXPANSION_SERVICE = "task_expansion.service"
OLD_EXPANSION_SERVICES = [
    "fnk0109.service",
    "fnk0109-expansion.service",
    "fnk0109-standby.service",
    "fnk0109-standby.timer",
]

# Web Monitor Constants
WEB_SERVICE = "fnk0109-web.service"
NGINX_CONF_PATH = "/etc/nginx/conf.d/fnk0109_web.conf"

STATUS_CACHE_DIR = "/var/run/fnk0109"
STATUS_CACHE_FILE = os.path.join(STATUS_CACHE_DIR, "status.json")
LOCAL_STATUS_FILE = os.path.join(CODE_DIR, "status.json")


def run_cmd(cmd, check=False):
    """Execute shell command and print execution info."""
    cmd_str = " ".join(cmd) if isinstance(cmd, list) else cmd
    print(f"  $ {cmd_str}")
    res = subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True)
    if check and res.returncode != 0:
        print(f"  [WARN] Command returned non-zero code {res.returncode}: {res.stderr.strip()}")
    return res.returncode, res.stdout, res.stderr


def require_root():
    """Ensure script is executed with root/sudo privileges on Linux."""
    if hasattr(os, "geteuid") and os.geteuid() != 0:
        print("[ERROR] Please run with sudo: sudo python3 uninstall.py")
        sys.exit(1)


def fix_directory_permissions(target_dir):
    """
    Ensure the directory and its contents have relaxed permissions (0o777 / 0o666),
    and restore ownership to the original non-root user (SUDO_USER) if run under sudo.
    This guarantees that users can delete or manage the repository without permission denied errors.
    """
    if not os.path.exists(target_dir):
        return

    sudo_user = os.environ.get("SUDO_USER")
    if sudo_user and shutil.which("chown"):
        try:
            run_cmd(["chown", "-R", f"{sudo_user}:{sudo_user}", target_dir])
        except Exception:
            pass

    try:
        os.chmod(target_dir, 0o777)
        for root, dirs, files in os.walk(target_dir):
            for d in dirs:
                try:
                    os.chmod(os.path.join(root, d), 0o777)
                except Exception:
                    pass
            for f in files:
                try:
                    os.chmod(os.path.join(root, f), 0o666)
                except Exception:
                    pass
    except Exception:
        pass


def confirm_prompt(prompt_text, default_no=True):
    """Ask for user confirmation (y/N or Y/n)."""
    default_str = " [y/N]: " if default_no else " [Y/n]: "
    try:
        choice = input(prompt_text + default_str).strip().lower()
    except (KeyboardInterrupt, EOFError):
        print("\nOperation cancelled.")
        return False

    if default_no:
        return choice in ("y", "yes")
    return choice not in ("n", "no")


# =====================================================================
# Option 1: Clean Log Files Only (Double Confirmation)
# =====================================================================
def clean_logs_action(auto_confirm=False):
    """
    Safely purge all telemetry logs and error records in Code/Logs/
    with strict double-confirmation to prevent accidental data loss.
    """
    print("\n" + "=" * 60)
    print("  [Option 1] Clean Log Files Only")
    print("=" * 60)

    if not os.path.exists(LOGS_DIR):
        print(f"  Logs directory does not exist: {LOGS_DIR}")
        print("  No log files found to clean.")
        return True

    # Count files and total size
    log_files = []
    total_bytes = 0
    for root, _, files in os.walk(LOGS_DIR):
        for f in files:
            fp = os.path.join(root, f)
            log_files.append(fp)
            try:
                total_bytes += os.path.getsize(fp)
            except Exception:
                pass

    size_mb = total_bytes / (1024 * 1024)
    print(f"  Target directory: {LOGS_DIR}")
    print(f"  Found {len(log_files)} log file(s), total size: {size_mb:.2f} MB")

    if not auto_confirm:
        # Prompt 1: Warning about permanent deletion of all telemetry & error logs
        print("\n  [WARNING]:")
        print("  This operation will PERMANENTLY DELETE all sensor telemetry")
        print("  logs and error records in Code/Logs/.")
        if not confirm_prompt("  Are you sure you want to clean all log files?"):
            print("  Operation cancelled. Logs preserved.")
            return False

        # Prompt 2: Second confirmation (cannot be undone)
        print("\n  [FINAL CONFIRMATION]:")
        print("  Please confirm again: This action CANNOT be undone!")
        if not confirm_prompt("  Proceed with deleting all logs?"):
            print("  Operation cancelled. Logs preserved.")
            return False

    # Execute deletion
    print("\n  Purging log files...")
    deleted_count = 0
    try:
        for item in os.listdir(LOGS_DIR):
            item_path = os.path.join(LOGS_DIR, item)
            if os.path.isdir(item_path):
                shutil.rmtree(item_path, ignore_errors=True)
            else:
                try:
                    os.remove(item_path)
                except Exception:
                    pass
            deleted_count += 1
    except Exception as e:
        print(f"  [WARN] Exception while cleaning logs: {e}")

    # Re-create empty Logs directory with open permissions
    os.makedirs(LOGS_DIR, exist_ok=True)
    fix_directory_permissions(LOGS_DIR)

    print(f"  Success: Log files cleared successfully! Purged {deleted_count} item(s).")
    print("  Logs directory is now empty and has full read/write permissions.")
    return True


# =====================================================================
# Option 2: Clean setup_expansion.py Background Daemon & Logs
# =====================================================================
def clean_expansion_action(auto_confirm=False):
    """
    Stop and uninstall task_expansion systemd service, kill lingering processes,
    remove status cache files, and purge log files.
    """
    print("\n" + "=" * 60)
    print("  [Option 2] Clean Expansion Daemon Service & Logs")
    print("=" * 60)

    if not auto_confirm:
        print("  This operation will:")
        print("    1. Stop and remove task_expansion.service")
        print("    2. Terminate all lingering task_expansion.py processes")
        print("    3. Remove /var/run/fnk0109/ status cache")
        print("    4. Purge all log files in Code/Logs/")
        print("    (Web monitor service and configuration will not be affected)")
        if not confirm_prompt("  Proceed with expansion daemon and log cleanup?"):
            print("  Operation cancelled.")
            return False

        if not confirm_prompt("  Final confirmation: Log files will also be permanently deleted. Proceed?"):
            print("  Operation cancelled.")
            return False

    # 1. Stop and disable services
    print("\n[1/4] Stopping expansion services...")
    all_svcs = [EXPANSION_SERVICE] + OLD_EXPANSION_SERVICES
    for s in all_svcs:
        run_cmd(["systemctl", "stop", s])
        run_cmd(["systemctl", "disable", s])
        svc_path = f"/etc/systemd/system/{s}"
        if os.path.exists(svc_path):
            try:
                os.remove(svc_path)
                print(f"  Removed service unit: {svc_path}")
            except Exception as e:
                print(f"  [WARN] Failed to delete {svc_path}: {e}")

    # 2. Kill leftover processes
    print("\n[2/4] Stopping background Python processes...")
    run_cmd(["pkill", "-9", "-f", "task_expansion.py"])
    run_cmd(["pkill", "-9", "-f", "fnk0109"])

    # 3. Clean status cache
    print("\n[3/4] Cleaning status cache files...")
    for f in [STATUS_CACHE_FILE, f"{STATUS_CACHE_FILE}.tmp", LOCAL_STATUS_FILE, f"{LOCAL_STATUS_FILE}.tmp"]:
        if os.path.exists(f):
            try:
                os.remove(f)
                print(f"  Removed cache file: {f}")
            except Exception:
                pass

    if os.path.exists(STATUS_CACHE_DIR):
        try:
            shutil.rmtree(STATUS_CACHE_DIR, ignore_errors=True)
        except Exception:
            pass

    # 4. Clean logs
    print("\n[4/4] Purging log files...")
    clean_logs_action(auto_confirm=True)

    # Reload systemd
    run_cmd(["systemctl", "daemon-reload"])

    # Fix permissions on Code/ directory
    fix_directory_permissions(CODE_DIR)

    print("\n" + "=" * 60)
    print("  Success: Expansion background service and logs removed successfully!")
    print("=" * 60)
    return True


# =====================================================================
# Option 2: Clean setup_web.py Web Monitor Service & Nginx Proxy
# =====================================================================
def clean_web_action(auto_confirm=False):
    """
    Stop and uninstall fnk0109-web systemd service, remove Nginx reverse proxy
    configuration, and reload Nginx. Keeps expansion daemon and logs intact.
    """
    print("\n" + "=" * 60)
    print("  [Option 2] Clean Web Monitor Service & Nginx Proxy")
    print("=" * 60)

    if not auto_confirm:
        print("  This operation will:")
        print("    1. Stop and remove fnk0109-web.service")
        print("    2. Terminate all web_expansion.py web server processes")
        print("    3. Remove /etc/nginx/conf.d/fnk0109_web.conf proxy config and reload Nginx")
        print("    (Expansion hardware daemon and logs will not be affected)")
        if not confirm_prompt("  Proceed with web monitor service uninstallation?"):
            print("  Operation cancelled.")
            return False

    # 1. Stop and disable web service
    print("\n[1/3] Stopping web monitor service...")
    run_cmd(["systemctl", "stop", WEB_SERVICE])
    run_cmd(["systemctl", "disable", WEB_SERVICE])
    svc_path = f"/etc/systemd/system/{WEB_SERVICE}"
    if os.path.exists(svc_path):
        try:
            os.remove(svc_path)
            print(f"  Removed service unit: {svc_path}")
        except Exception as e:
            print(f"  [WARN] Failed to remove {svc_path}: {e}")

    # 2. Kill web processes
    print("\n[2/3] Stopping web server processes...")
    run_cmd(["pkill", "-9", "-f", "web_expansion.py"])

    # 3. Remove Nginx proxy configuration if present
    print("\n[3/3] Checking Nginx reverse proxy configuration...")
    if os.path.exists(NGINX_CONF_PATH):
        try:
            os.remove(NGINX_CONF_PATH)
            print(f"  Removed Nginx config: {NGINX_CONF_PATH}")
            if shutil.which("nginx"):
                rc, _, _ = run_cmd(["nginx", "-t"])
                if rc == 0:
                    run_cmd(["systemctl", "reload", "nginx"])
                    print("  Nginx reloaded successfully.")
        except Exception as e:
            print(f"  [WARN] Error removing Nginx config: {e}")
    else:
        print("  No Nginx configuration found.")

    run_cmd(["systemctl", "daemon-reload"])

    print("\n" + "=" * 60)
    print("  Success: Web monitor service and Nginx proxy uninstalled successfully!")
    print("=" * 60)
    return True


# =====================================================================
# Option 3: Clean Everything (All Services, Web, Logs, Permissions)
# =====================================================================
def clean_all_action(auto_confirm=False):
    """
    Perform complete uninstall of all components: Expansion daemon, Web monitor,
    Nginx proxy, caches, and logs, then restore full directory permissions.
    """
    print("\n" + "=" * 60)
    print("  [Option 3] Clean Everything (Complete Uninstall)")
    print("=" * 60)

    if not auto_confirm:
        print("  [WARNING]:")
        print("  This will completely uninstall all background services, web monitor,")
        print("  Nginx reverse proxy, runtime caches, and permanently clear all logs!")
        if not confirm_prompt("  Proceed with full uninstall?"):
            print("  Operation cancelled.")
            return False

        print("\n  [FINAL CONFIRMATION]:")
        print("  This action CANNOT be undone. Are you sure you want to proceed?")
        if not confirm_prompt("  Confirm full uninstall?"):
            print("  Operation cancelled.")
            return False

    # Execute Web clean
    clean_web_action(auto_confirm=True)

    # Execute Expansion clean (which also cleans logs)
    clean_expansion_action(auto_confirm=True)

    # Restore ownership of entire repo to sudo user
    fix_directory_permissions(BASE_DIR)

    print("\n" + "=" * 60)
    print("  Success: All services, proxies, caches, and logs removed successfully!")
    print("  Full directory read/write permissions restored.")
    print("  You can now safely keep or delete this folder.")
    print("=" * 60)
    return True


# =====================================================================
# Interactive Main Menu
# =====================================================================
def print_menu():
    print("\n" + "=" * 62)
    print("   Freenove NAS Kit (FNK0109) - Uninstaller & Cleaner")
    print("=" * 62)
    print("  Please select an option:")
    print()
    print("  [0] Cancel / Exit")
    print("  [1] Clean log files only")
    print("  [2] Clean web monitor service & Nginx proxy")
    print("  [3] Clean everything (Complete Uninstall)")
    print("=" * 62)


def main():
    args = sys.argv[1:]
    if "-h" in args or "--help" in args:
        print(__doc__)
        print_menu()
        return

    require_root()
    if "--logs-only" in args:
        clean_logs_action(auto_confirm=("-y" in args))
        return
    if "--web" in args:
        clean_web_action(auto_confirm=("-y" in args))
        return
    if "--all" in args:
        clean_all_action(auto_confirm=("-y" in args))
        return

    # Interactive menu loop
    while True:
        print_menu()
        try:
            choice = input("Enter choice [0-3]: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nOperation cancelled. Exiting.")
            break

        if choice in ("0", "q", "exit"):
            print("Operation cancelled. Exiting without changes.")
            break
        elif choice == "1":
            clean_logs_action(auto_confirm=False)
            break
        elif choice == "2":
            clean_web_action(auto_confirm=False)
            break
        elif choice == "3":
            clean_all_action(auto_confirm=False)
            break
        else:
            print("Invalid input. Please enter a number between 0 and 3.")


if __name__ == "__main__":
    main()
