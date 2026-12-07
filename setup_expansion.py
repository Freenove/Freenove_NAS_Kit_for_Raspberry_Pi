#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
setup_expansion.py - One-Click Expansion Daemon Installer & Service Manager
For Freenove NAS Case for Raspberry Pi (FNK0109)

Usage:
  sudo python3 setup_expansion.py            # Install / Re-create & start background service
  sudo python3 setup_expansion.py --status   # Check service status
  sudo python3 setup_expansion.py --restart  # Restart background service
  sudo python3 setup_expansion.py --uninstall# Stop and remove background service (logs are kept)
"""

import os
import sys
import subprocess
import shutil
import time

SERVICE_NAME = "task_expansion.service"
OLD_SERVICES = ["fnk0109.service", "fnk0109-expansion.service", "fnk0109-standby.service", "fnk0109-standby.timer"]


def run_cmd(cmd, check=False):
    """Execute shell command and print output."""
    cmd_str = " ".join(cmd) if isinstance(cmd, list) else cmd
    print(f"  $ {cmd_str}")
    res = subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True)
    if check and res.returncode != 0:
        print(f"[ERROR] Command failed with code {res.returncode}: {res.stderr}")
    return res.returncode, res.stdout, res.stderr


def require_root():
    """Ensure script is run with root/sudo privileges."""
    if os.geteuid() != 0:
        print("[ERROR] Please run with sudo: sudo python3 setup_expansion.py")
        sys.exit(1)


def find_code_dir():
    """Locate the Code/ directory containing task_expansion.py."""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    if os.path.exists(os.path.join(current_dir, "task_expansion.py")):
        return current_dir
    code_sub = os.path.join(current_dir, "Code")
    if os.path.exists(os.path.join(code_sub, "task_expansion.py")):
        return code_sub
    # Fallback to standard path
    standard_path = "/home/pi/Freenove_Nas_Case_for_Raspberry_Pi/Code"
    if os.path.exists(os.path.join(standard_path, "task_expansion.py")):
        return standard_path
    print(f"[ERROR] Could not find task_expansion.py in {current_dir} or {code_sub}")
    sys.exit(1)


def check_and_install_dependencies():
    """Install required apt dependencies."""
    print("\n[1/4] Checking Python & system dependencies...")
    pkgs = ["python3-smbus2", "python3-smbus", "i2c-tools", "smartmontools", "hdparm"]
    missing = []
    for pkg in pkgs:
        rc, _, _ = run_cmd(["dpkg", "-s", pkg])
        if rc != 0:
            missing.append(pkg)

    if missing:
        print(f"  Installing missing packages: {', '.join(missing)}...")
        env = os.environ.copy()
        env["DEBIAN_FRONTEND"] = "noninteractive"
        run_cmd(["apt-get", "update", "-qq"], check=False)
        run_cmd(["apt-get", "install", "-y", "-qq"] + missing, check=False)
    else:
        print("  All required dependencies are installed.")


def cleanup_old_services():
    """Thoroughly stop and clean previous expansion processes & systemd units while keeping logs intact."""
    print("\n[2/4] Cleaning previous background services & running processes...")
    all_to_stop = [SERVICE_NAME] + OLD_SERVICES
    for s in all_to_stop:
        run_cmd(["systemctl", "stop", s])
        run_cmd(["systemctl", "disable", s])
        svc_file = f"/etc/systemd/system/{s}"
        if os.path.exists(svc_file):
            try:
                os.remove(svc_file)
                print(f"  Removed old service file: {svc_file}")
            except Exception as e:
                print(f"  [WARN] Failed to delete {svc_file}: {e}")

    # Kill any leftover or hung background Python processes
    print("  Stopping any leftover task_expansion processes...")
    run_cmd(["pkill", "-9", "-f", "task_expansion.py"])
    run_cmd(["pkill", "-9", "-f", "fnk0109"])

    # Clean temporary status cache files
    for tmp_f in ["/var/run/fnk0109/status.json.tmp", "/var/run/fnk0109/status.json"]:
        if os.path.exists(tmp_f):
            try:
                os.remove(tmp_f)
            except Exception:
                pass

    run_cmd(["systemctl", "daemon-reload"])
    run_cmd(["systemctl", "reset-failed"])
    time.sleep(1.0)
    print("  ✅ Background cleanup complete. (Logs/ directory is fully preserved)")


def create_and_start_service(code_dir):
    """Generate systemd unit and start task_expansion service."""
    print(f"\n[3/4] Creating systemd service for: {code_dir}/task_expansion.py...")
    service_content = f"""[Unit]
Description=Freenove NAS Case Expansion Controller Daemon
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory={code_dir}
ExecStart=/usr/bin/python3 {code_dir}/task_expansion.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
"""
    svc_target = f"/etc/systemd/system/{SERVICE_NAME}"
    with open(svc_target, "w", encoding="utf-8") as f:
        f.write(service_content)
    os.chmod(svc_target, 0o644)
    print(f"  Service unit created: {svc_target}")

    print("\n[4/4] Reloading systemd and enabling service...")
    run_cmd(["systemctl", "daemon-reload"])
    run_cmd(["systemctl", "enable", "--now", SERVICE_NAME])
    time.sleep(1.5)

    rc, stdout, _ = run_cmd(["systemctl", "is-active", SERVICE_NAME])
    if rc == 0 and "active" in stdout:
        print("\n" + "=" * 60)
        print(f"✅ Success: {SERVICE_NAME} is active and running in background!")
        print("=" * 60)
        print(f"  - Working Directory : {code_dir}")
        print(f"  - Config File       : {code_dir}/expansion_config.json")
        print(f"  - Logs Directory    : {code_dir}/Logs/")
        print("  - View logs         : sudo journalctl -u task_expansion -f")
        print("=" * 60)
    else:
        print(f"\n[WARN] Service status: {stdout.strip()}. Check with: sudo journalctl -u {SERVICE_NAME} -e")


def show_status():
    """Print current service status."""
    print(f"=== {SERVICE_NAME} Status ===")
    run_cmd(["systemctl", "status", SERVICE_NAME, "--no-pager"])


def do_restart():
    """Restart service."""
    print(f"Restarting {SERVICE_NAME}...")
    run_cmd(["systemctl", "restart", SERVICE_NAME])
    time.sleep(1)
    show_status()


def do_uninstall():
    """Stop and remove expansion service while keeping log files."""
    require_root()
    print("Uninstalling Expansion background service...")
    cleanup_old_services()
    print("✅ Expansion service uninstalled. Your Logs/ directory remains intact.")


def main():
    if "--status" in sys.argv:
        show_status()
        return
    if "--restart" in sys.argv:
        require_root()
        do_restart()
        return
    if "--uninstall" in sys.argv:
        do_uninstall()
        return

    require_root()
    print("============================================================")
    print("  Freenove NAS Case - Setup Expansion Controller")
    print("============================================================")
    code_dir = find_code_dir()
    check_and_install_dependencies()
    cleanup_old_services()

    # Obtain data from MCU and save it to expansion_config.json (do NOT write downward to MCU)
    try:
        if code_dir not in sys.path:
            sys.path.insert(0, code_dir)
        import api_expansion
        config_path = os.path.join(code_dir, "expansion_config.json")
        print("\nFetching current hardware settings from MCU...")
        if api_expansion.sync_mcu_to_config(config_path):
            print("  ✅ MCU hardware configuration successfully written to expansion_config.json")
        else:
            print("  [INFO] MCU read skipped or I2C unavailable, retaining existing config.")
    except Exception as e:
        print(f"  [WARN] Notice during MCU sync: {e}")

    create_and_start_service(code_dir)


if __name__ == "__main__":
    main()
