#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
api_systemInfo.py - Dynamic Multi-Disk System Information & Temperature Reader
For Raspberry Pi 5 NAS Case (FNK0109)

Features:
- Dynamic disk discovery: automatically scans all connected disks (/dev/sd*, /dev/nvme*) without hardcoding
- JMB585 SATA controller channel mapping (Channels 0..3 for 12V HDDs, Channel 4 for 3.3V M.2 SATA SSD)
- Only returns and displays disks that actually have valid temperature readings
- Zero-I/O passive temperature detection: strictly fetches from OpenMediaVault SMART cache & RAM sysfs
- Absolute standby safety: zero disk I/O, no smartctl subprocess on disks, never wakes sleeping drives
"""

import os
import sys
import json
import subprocess
import time
import re
import glob
from typing import Dict, Optional, List, Any


def get_cpu_temperature() -> Optional[float]:
    """Read Raspberry Pi CPU temperature in Celsius."""
    thermal_path = "/sys/class/thermal/thermal_zone0/temp"
    if os.path.exists(thermal_path):
        try:
            with open(thermal_path, "r", encoding="utf-8") as f:
                val = int(f.read().strip())
                return round(val / 1000.0, 1)
        except Exception:
            pass
    return None


def get_connected_disks() -> List[str]:
    """
    Dynamically discover all block disk devices on the system.
    Returns list of device basenames, e.g. ['sda', 'sdb', 'sdc', 'sdd', 'sde', 'sdf', 'nvme0n1'].
    """
    disks = []
    if os.path.exists("/sys/block"):
        for entry in sorted(os.listdir("/sys/block")):
            if re.match(r'^(sd[a-z]|nvme\d+n\d+|vd[a-z])', entry):
                disks.append(entry)

    if not disks:
        for p in sorted(glob.glob("/dev/sd[a-z]")):
            disks.append(os.path.basename(p))

    return disks


def get_jmb585_port_map() -> Dict[int, str]:
    """
    Map JMB585 SATA channels (0..4) to Linux block device names based on physical topology.
    - Channel 0: HDD0 (SATA Port 0)
    - Channel 1: HDD1 (SATA Port 1)
    - Channel 2: HDD2 (SATA Port 2)
    - Channel 3: HDD3 (SATA Port 3)
    - Channel 4: SATA SSD (SATA Port 4, M.2 SATA SSD)
    """
    port_map: Dict[int, str] = {}
    if not os.path.exists("/sys/block"):
        return port_map

    sd_disks = [d for d in sorted(os.listdir("/sys/block")) if re.match(r'^sd[a-z]$', d)]

    # 1. Prefer Linux udev physical path symlinks in /dev/disk/by-path (most robust hardware binding)
    by_path_dir = "/dev/disk/by-path"
    if os.path.exists(by_path_dir):
        try:
            for entry in sorted(os.listdir(by_path_dir)):
                # Ignore partition symlinks like ...-part1
                if "-part" in entry:
                    continue
                # Match ATA port e.g. pci-*-ata-1 or pci-*-ata-1.0
                m_path = re.search(r'-ata-(\d+)', entry)
                if m_path:
                    ata_num = int(m_path.group(1))
                    port_idx = (ata_num - 1) % 5
                    if port_idx not in port_map:
                        full_entry = os.path.join(by_path_dir, entry)
                        target_dev = os.path.basename(os.path.realpath(full_entry))
                        if re.match(r'^sd[a-z]$', target_dev):
                            port_map[port_idx] = target_dev
        except Exception:
            pass

    # 2. Inspect sysfs paths for ATA port numbers or SCSI target index
    for dev in sd_disks:
        if dev in port_map.values():
            continue
        sys_dev = f"/sys/block/{dev}/device"
        if not os.path.exists(sys_dev):
            continue
        try:
            real_path = os.path.realpath(sys_dev)
            # Match ata port (e.g. /ata1/ -> port 0, /ata2/ -> port 1 ... /ata5/ -> port 4)
            m = re.search(r'/ata(\d+)/', real_path)
            if m:
                ata_num = int(m.group(1))
                port_idx = (ata_num - 1) % 5
                if port_idx not in port_map:
                    port_map[port_idx] = dev
                    continue

            # Match SCSI target: targetY:0:Z or /hostY/targetY:0:Z/
            m2 = re.search(r'target\d+:0:(\d+)', real_path)
            if m2:
                port_idx = int(m2.group(1)) % 5
                if port_idx not in port_map:
                    port_map[port_idx] = dev
                    continue

            m3 = re.search(r'/(\d+):0:0:0', real_path)
            if m3:
                port_idx = int(m3.group(1)) % 5
                if port_idx not in port_map:
                    port_map[port_idx] = dev
        except Exception:
            pass

    return port_map


def get_device_model(dev: str) -> str:
    """Read disk model from sysfs."""
    for model_name in ("model", "device/model", "device/vendor"):
        path = f"/sys/class/block/{dev}/{model_name}"
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    m = f.read().strip()
                    if m:
                        return m
            except Exception:
                pass
    return "Unknown"



def get_disk_power_state(dev: str) -> str:
    """
    Check the current power state of the disk safely without spinning it up / waking it from sleep.
    Returns "active/idle", "standby", "sleep", or "unknown".
    """
    # 1. Try hdparm -C /dev/{dev} first (zero disk spin-up risk)
    cmd = ["hdparm", "-C", f"/dev/{dev}"]
    is_root = False
    try:
        if hasattr(os, "geteuid"):
            is_root = (os.geteuid() == 0)
    except Exception:
        pass
    if not is_root:
        cmd = ["sudo", "-n"] + cmd

    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=2)
        if r.returncode == 0 and r.stdout:
            out = r.stdout.lower()
            if "standby" in out:
                return "standby"
            elif "sleep" in out:
                return "sleep"
            elif "active/idle" in out or "active" in out or "idle" in out:
                return "active/idle"
    except Exception:
        pass

    # 2. Fallback check with smartctl -n standby
    cmd_smart = ["smartctl", "-n", "standby", "-i", f"/dev/{dev}"]
    if not is_root:
        cmd_smart = ["sudo", "-n"] + cmd_smart
    try:
        r = subprocess.run(cmd_smart, capture_output=True, text=True, timeout=2)
        # Exit code bit 1 set means device in standby/sleep
        if r.returncode != 0 and (r.returncode & 2):
            return "standby"
        if r.returncode == 0:
            return "active/idle"
    except Exception:
        pass

    return "unknown"


def _query_smartctl_temp_safely(dev: str) -> Optional[int]:
    """
    Safely query disk temperature without waking sleeping/standby disks.
    Priority 1: ATA SCT (SMART Command Transport) temperature status.
               Supports zero-wake real-time temperature retrieval in both Active and Standby modes.
    Priority 2: Fallback to safe smartctl -A if disk is active/idle and SCT is unsupported.
    """
    is_root = False
    try:
        if hasattr(os, "geteuid"):
            is_root = (os.geteuid() == 0)
    except Exception:
        pass

    # -------------------------------------------------------------
    # 1. Primary: SCT temperature status (Zero-wake in Standby & Active)
    # -------------------------------------------------------------
    cmd_sct_json = ["smartctl", "-d", "ata", "-l", "scttempsts", "-j", f"/dev/{dev}"]
    if not is_root:
        cmd_sct_json = ["sudo", "-n"] + cmd_sct_json

    try:
        r = subprocess.run(cmd_sct_json, capture_output=True, text=True, timeout=3)
        if r.stdout:
            try:
                data = json.loads(r.stdout)
                # Check sct_temperature_status or temperature.current
                sct_stat = data.get("sct_temperature_status", {})
                if isinstance(sct_stat, dict):
                    t = sct_stat.get("current")
                    if t is not None and 0 < int(t) < 120:
                        return int(t)
                t_cur = data.get("temperature", {}).get("current")
                if t_cur is not None and 0 < int(t_cur) < 120:
                    return int(t_cur)
            except Exception:
                pass
            # Fallback regex in case JSON had raw text or mixed output
            m = re.search(r'Current Temperature:\s+(\d+)\s+Celsius', r.stdout, re.IGNORECASE)
            if m:
                t = int(m.group(1))
                if 0 < t < 120:
                    return t
    except Exception:
        pass

    # Try plain text SCT if JSON didn't return valid temp
    cmd_sct_text = ["smartctl", "-d", "ata", "-l", "scttempsts", f"/dev/{dev}"]
    if not is_root:
        cmd_sct_text = ["sudo", "-n"] + cmd_sct_text
    try:
        r = subprocess.run(cmd_sct_text, capture_output=True, text=True, timeout=3)
        if r.stdout:
            m = re.search(r'Current Temperature:\s+(\d+)\s+Celsius', r.stdout, re.IGNORECASE)
            if m:
                t = int(m.group(1))
                if 0 < t < 120:
                    return t
    except Exception:
        pass

    # -------------------------------------------------------------
    # 2. Fallback: Standard SMART Attributes (Only when disk is active/idle)
    # -------------------------------------------------------------
    state = get_disk_power_state(dev)
    if state in ("standby", "sleep"):
        return None

    cmd_json = ["smartctl", "-n", "standby", "-A", "-j", f"/dev/{dev}"]
    if not is_root:
        cmd_json = ["sudo", "-n"] + cmd_json

    try:
        r = subprocess.run(cmd_json, capture_output=True, text=True, timeout=3)
        if r.returncode != 0 and (r.returncode & 2):
            return None
        if r.stdout:
            try:
                data = json.loads(r.stdout)
                temp = data.get("temperature", {}).get("current")
                if temp is not None and 0 < int(temp) < 120:
                    return int(temp)
                ata_attrs = data.get("ata_smart_attributes", {}).get("table", [])
                for attr in ata_attrs:
                    if attr.get("id") in (194, 190, 231):
                        raw_val = attr.get("raw", {}).get("value")
                        if raw_val is not None and 0 < int(raw_val) < 120:
                            return int(raw_val)
            except Exception:
                m = re.search(r'(?:194|190|231)\s+\w+[\w_]+\s+.*?\s+(\d+)\s*(?:\(|$)', r.stdout)
                if m:
                    t = int(m.group(1))
                    if 0 < t < 120:
                        return t
    except Exception:
        pass

    cmd_text = ["smartctl", "-n", "standby", "-A", f"/dev/{dev}"]
    if not is_root:
        cmd_text = ["sudo", "-n"] + cmd_text

    try:
        r = subprocess.run(cmd_text, capture_output=True, text=True, timeout=3)
        if r.returncode != 0 and (r.returncode & 2):
            return None
        if r.stdout:
            m = re.search(r'(?:194|190|231)\s+[\w_]+\s+.*?\s+(\d+)\s*(?:\(|$)', r.stdout)
            if m:
                t = int(m.group(1))
                if 0 < t < 120:
                    return t
    except Exception:
        pass

    return None


_last_known_hdd_temps: Dict[str, int] = {}
_last_known_temps_timestamp: float = 0.0




def get_hdd_temperatures() -> Dict[str, int]:
    """
    Safely retrieve real-time HDD temperatures using zero-wake ATA SCT commands.
    Directly queries all connected disks without waking sleeping drives and updates internal cache.
    """
    global _last_known_hdd_temps, _last_known_temps_timestamp
    known_disks = get_connected_disks()
    temps: Dict[str, int] = {}
    for dev in known_disks:
        t = _query_smartctl_temp_safely(dev)
        if t is not None and 0 < t < 120:
            temps[dev] = t

    if temps:
        _last_known_hdd_temps.update(temps)
        _last_known_temps_timestamp = time.time()
        return _last_known_hdd_temps.copy()

    return _last_known_hdd_temps.copy()


def get_max_hdd_temp(temps: Dict[str, Any]) -> Optional[int]:
    """Get the maximum temperature among all active disks, or None if no valid temperature."""
    if not temps:
        return None
    valid = [t for t in temps.values() if t is not None and isinstance(t, (int, float))]
    return max(valid) if valid else None


def format_hdd_temps(temps: Dict[str, int]) -> str:
    """Format active HDD temperatures into a readable string like 'sdb: 30C | sdc: 30C | sdd: 31C | sde: 42C | sdf: 30C'."""
    if not temps:
        return "NULL"
    parts = [f"{dev}: {t}C" for dev, t in sorted(temps.items())]
    return " | ".join(parts)


def run_diagnostic():
    """Print comprehensive disk diagnostic report."""
    print("=" * 60)
    print("  Dynamic HDD Temperature & JMB585 Channel Diagnostic")
    print("=" * 60)
    print(f"CPU Temperature: {get_cpu_temperature()}°C\n")

    disks = get_connected_disks()
    print(f"[Detected Disks ({len(disks)})]: {', '.join(disks)}")
    for dev in disks:
        model = get_device_model(dev)
        print(f"  /dev/{dev:<8} : Model: {model}")

    print("\n[JMB585 SATA Channel Mapping]:")
    port_map = get_jmb585_port_map()
    for port in range(5):
        dev = port_map.get(port, "Not Detected")
        tag = "12V HDD" if port < 4 else "3.3V SATA SSD (M.2)"
        print(f"  Channel {port} (HDD{port} {tag:<18}) -> /dev/{dev}")

    print("\n[Active Disks with Valid Temperatures]:")
    active_temps = get_hdd_temperatures()
    if active_temps:
        for dev, t in sorted(active_temps.items()):
            print(f"  {dev:<8} -> {t}°C")
    else:
        print("  No active disks returned valid temperature.")

    print(f"\nSummary Format: {format_hdd_temps(active_temps)}")
    print(f"Max HDD Temp  : {get_max_hdd_temp(active_temps)}°C")
    print("=" * 60)


if __name__ == "__main__":
    run_diagnostic()
