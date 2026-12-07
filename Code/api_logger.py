#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
api_logger.py - Hourly & Daily JSON Logger with Out-of-Range Anomaly & Lifecycle Event Logging
For Raspberry Pi 5 NAS Case (FNK0109)

Features:
- Organizes logs under Code/Logs/<YYYY.M.D>/
- Generates hourly JSON log files: log_<YYYY.M.D>.<am/pm><H>.json (e.g. log_2026.8.22.pm16.json)
- Records MCU telemetry, system metrics, and dynamic HDD temperatures every 1 minute
- Out-of-range anomaly detection: validates all I2C telemetry against expected physical scopes (e.g., fan speed 0~3000 RPM)
- Lifecycle event logging: records daemon startup, graceful shutdown, manual exit, and fatal error events
"""

import os
import sys
import json
import re
import threading
from datetime import datetime
from typing import Dict, Any, Optional, Tuple, List

# Default log directory under Code/Logs
LOG_BASE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Logs")

_log_lock = threading.Lock()
_current_log_hour: Optional[int] = None
_current_log_day: Optional[str] = None
_log_seq_counter: int = 0

# ==================== Telemetry Validation Ranges ====================
# Defines expected bounds for telemetry read from MCU / system.
# Format: (min_val, max_val, unit_string)
VALIDATION_RULES: Dict[str, Tuple[Optional[float], Optional[float], str]] = {
    "fan_speed": (0, 3000, "RPM"),                   # Fan speed: 0 ~ 3000 RPM (custom fan rated 2500 RPM, >3000 is abnormal)
    "fan_duty": (0, 255, "duty"),                    # Fan PWM duty: 0 ~ 255 (or 0 ~ 100)
    "fan_mode": (0, 2, "mode"),                      # 0=OFF, 1=Manual, 2=Auto
    "fan_frequency": (0, 50000, "Hz"),               # Fan PWM frequency: 0 ~ 50000 Hz
    "schmitt_threshold": (0, 3, "°C"),               # Schmitt trigger threshold: 0 ~ 3 °C
    "case_temp": (0, 85, "°C"),                      # Case temperature: 0 ~ 85 °C
    "cpu_temp": (0, 90, "°C"),                      # CPU temperature: 0 ~ 90 °C
    "hdd_5v": (0, 1, "bool"),                        # HDD 5V power state: 0 or 1
    "hdd0_12v": (0, 1, "bool"),                      # HDD0 12V state: 0 or 1
    "hdd1_12v": (0, 1, "bool"),                      # HDD1 12V state: 0 or 1
    "hdd2_12v": (0, 1, "bool"),                      # HDD2 12V state: 0 or 1
    "hdd3_12v": (0, 1, "bool"),                      # HDD3 12V state: 0 or 1
    "hdd4_3v3": (0, 1, "bool"),                      # HDD4 3V3 state: 0 or 1
    "hdd_on_delay": (0, 10000, "ms"),                # Power-on delay: 0 ~ 10000 ms
    "voltage_vin": (11900, 23600, "mV"),             # VIN voltage: 11900 ~ 23600 mV
    "voltage_12v": (11400, 12600, "mV"),             # HDD 12V voltage: 11400 ~ 12600 mV
    "voltage_5v": (4800, 5200, "mV"),                # HDD 5V voltage: 4800 ~ 5200 mV
    "voltage_pi": (4800, 5300, "mV"),                # Raspberry Pi voltage: 4800 ~ 5300 mV
    "voltage_mcu": (3150, 3450, "mV"),               # MCU VREF voltage: 3150 ~ 3450 mV
    "voltage_1v25": (1200, 1300, "mV"),              # Core 1.25V voltage: 1200 ~ 1300 mV
}


def get_log_dir_and_filename(dt: Optional[datetime] = None) -> Tuple[str, str]:
    """Return (daily_directory_path, hourly_filename)."""
    now = dt or datetime.now()
    day_str = f"{now.year}.{now.month}.{now.day}"
    hour = now.hour
    hour_suffix = f"pm{hour}" if hour >= 12 else f"am{hour}"
    filename = f"log_{day_str}.{hour_suffix}.json"
    day_dir = os.path.join(LOG_BASE_DIR, day_str)
    return day_dir, filename


def validate_telemetry(mcu_data: Dict[str, Any], hdd_temps: Optional[Dict[str, Any]] = None,
                       cpu_temp: Optional[float] = None) -> List[Dict[str, Any]]:
    """
    Validate telemetry data against expected physical ranges.
    Returns a list of anomaly detail dicts if any values are out of bounds or missing.
    """
    anomalies: List[Dict[str, Any]] = []

    # 1. Validate MCU telemetry fields
    for field, (min_v, max_v, unit) in VALIDATION_RULES.items():
        if field == "cpu_temp":
            val = cpu_temp
        else:
            val = mcu_data.get(field)

        if val is None:
            if field.startswith("voltage_"):
                # Do not treat missing voltage telemetry as an error if rail is off
                continue
            # None indicates communication error or unread register
            anomalies.append({
                "field": field,
                "value": None,
                "expected_range": f"{min_v} ~ {max_v}" if min_v is not None else "valid",
                "unit": unit,
                "reason": "Value is None (I2C read failure or sensor missing)"
            })
            continue

        if isinstance(val, (int, float)):
            if min_v is not None and val < min_v:
                anomalies.append({
                    "field": field,
                    "value": val,
                    "expected_range": f"{min_v} ~ {max_v}",
                    "unit": unit,
                    "reason": f"Value {val} below minimum {min_v}"
                })
            elif max_v is not None and val > max_v:
                anomalies.append({
                    "field": field,
                    "value": val,
                    "expected_range": f"{min_v} ~ {max_v}",
                    "unit": unit,
                    "reason": f"Value {val} exceeds maximum {max_v}"
                })
    
    # 2. Validate fan auto threshold
    auto_temps = mcu_data.get("fan_auto_temp_threshold")
    if isinstance(auto_temps, (list, tuple)):
        for idx, t in enumerate(auto_temps):
            if isinstance(t, (int, float)) and (t < 20 or t > 80):
                anomalies.append({
                    "field": f"fan_auto_temp_threshold[{idx}]",
                    "value": t,
                    "expected_range": "20 ~ 80",
                    "unit": "°C",
                    "reason": f"Node T{idx} temp {t}°C is out of bounds (20~80°C)"
                })
    auto_duties = mcu_data.get("fan_auto_duty_threshold")
    if isinstance(auto_duties, (list, tuple)):
        for idx, d in enumerate(auto_duties):
            if isinstance(d, (int, float)) and (d < 0 or d > 255):
                anomalies.append({
                    "field": f"fan_auto_duty_threshold[{idx}]",
                    "value": d,
                    "expected_range": "0 ~ 255",
                    "unit": "duty",
                    "reason": f"Node D{idx} duty {d} is out of bounds (0~255)"
                })

    # 3. Validate HDD temperatures (each disk should be 0 ~ 70 °C if present)
    if hdd_temps:
        for dev, t in hdd_temps.items():
            if t is not None and isinstance(t, (int, float)):
                if t < 0 or t > 70:
                    anomalies.append({
                        "field": f"hdd_temp_{dev}",
                        "value": t,
                        "expected_range": "0 ~ 70",
                        "unit": "°C",
                        "reason": f"HDD {dev} temperature {t}°C out of normal bounds (0~70°C)"
                    })

    return anomalies


def build_log_record(mcu_data: Dict[str, Any], hdd_temps: Dict[str, Any],
                     cpu_temp: Optional[float] = None) -> Dict[str, Any]:
    """Assemble a structured telemetry record dict."""
    now = datetime.now()
    max_hdd = None
    valid_hdd = [t for t in hdd_temps.values() if t is not None and isinstance(t, (int, float))]
    if valid_hdd:
        max_hdd = max(valid_hdd)

    i2c_addr = mcu_data.get("i2c_address")
    i2c_addr_str = f"0x{i2c_addr:02X}" if isinstance(i2c_addr, int) else (str(i2c_addr) if i2c_addr else None)

    return {
        "timestamp": now.strftime("%Y-%m-%d %H:%M:%S"),
        "device_info": {
            "i2c_address": i2c_addr_str,
            "brand": mcu_data.get("brand"),
            "version": mcu_data.get("version"),
        },
        "voltages": {
            "vin": mcu_data.get("voltage_vin"),
            "hdd_12v": mcu_data.get("voltage_12v"),
            "hdd_5v": mcu_data.get("voltage_5v"),
            "pi": mcu_data.get("voltage_pi"),
            "mcu": mcu_data.get("voltage_mcu"),
            "core_1v25": mcu_data.get("voltage_1v25"),
        },
        "power_status": {
            "hdd_5v": mcu_data.get("hdd_5v"),
            "hdd_12v_all": mcu_data.get("hdd_12v_all"),
            "hdd0_12v": mcu_data.get("hdd0_12v"),
            "hdd1_12v": mcu_data.get("hdd1_12v"),
            "hdd2_12v": mcu_data.get("hdd2_12v"),
            "hdd3_12v": mcu_data.get("hdd3_12v"),
            "hdd4_3v3": mcu_data.get("hdd4_3v3"),
            "hdd_on_delay": mcu_data.get("hdd_on_delay"),
        },
        "fan_status": {
            "fan_mode": mcu_data.get("fan_mode"),
            "fan_frequency": mcu_data.get("fan_frequency"),
            "fan_duty": mcu_data.get("fan_duty"),
            "fan_speed": mcu_data.get("fan_speed"),
            "fan_auto_temp_threshold": mcu_data.get("fan_auto_temp_threshold"),
            "fan_auto_duty_threshold": mcu_data.get("fan_auto_duty_threshold"),
            "schmitt_threshold": mcu_data.get("schmitt_threshold"),
            "fan_check": mcu_data.get("fan_check"),
        },
        "temperature": {
            "case_temp": mcu_data.get("case_temp"),
            "cpu_temp": cpu_temp,
            "hdd_temp_set": mcu_data.get("last_hdd_temp_set"),
        },
        "hdd_temperatures": hdd_temps,
        "hdd_temperatures_max": max_hdd,
    }


def write_log(record: Dict[str, Any]) -> str:
    """
    Append a log record into the current hourly JSON log file.
    Creates daily directory if not present. Maintains seq numbering strictly per hour.
    """
    now = datetime.now()
    day_dir, filename = get_log_dir_and_filename(now)
    os.makedirs(day_dir, exist_ok=True)
    try:
        os.chmod(LOG_BASE_DIR, 0o777)
        os.chmod(day_dir, 0o777)
    except Exception:
        pass
    filepath = os.path.join(day_dir, filename)

    with _log_lock:
        # Strictly determine seq from the current count of records in the hourly log file (0-indexed)
        record["seq"] = _calculate_next_seq(filepath)

        json_str = json.dumps(record, ensure_ascii=False, indent=2)
        # Format arrays into a single-line array: [ x, y, ... ]
        for key, arr in [
            ("hdd_12v_all", record.get("power_status", {}).get("hdd_12v_all")),
            ("fan_auto_temp_threshold", record.get("fan_status", {}).get("fan_auto_temp_threshold")),
            ("fan_auto_duty_threshold", record.get("fan_status", {}).get("fan_auto_duty_threshold")),
        ]:
            if isinstance(arr, list):
                formatted_arr = "[ " + ", ".join(str(x) for x in arr) + " ]"
                json_str = re.sub(rf'("{key}":\s*)\[[\s\d,]+\]', r'\g<1>' + formatted_arr, json_str)

        with open(filepath, "a", encoding="utf-8") as f:
            f.write(json_str + "\n\n")

        try:
            os.chmod(filepath, 0o666)
        except Exception:
            pass

    return filepath


def write_event_log(event_type: str, message: str, extra: Optional[Dict[str, Any]] = None) -> str:
    """
    Append a daemon lifecycle event record (DAEMON_START, DAEMON_STOP, DAEMON_ERROR) into the log file.
    """
    now = datetime.now()
    record: Dict[str, Any] = {
        "timestamp": now.strftime("%Y-%m-%d %H:%M:%S"),
        "event": event_type,
        "message": message,
    }
    if extra:
        record.update(extra)

    return write_log(record)


def write_anomaly_log(anomalies: List[Dict[str, Any]], raw_data: Optional[Dict[str, Any]] = None) -> str:
    """
    Append a data anomaly record (DATA_ANOMALY) into the log file with timestamp, anomaly details, and seq.
    """
    now = datetime.now()
    record: Dict[str, Any] = {
        "timestamp": now.strftime("%Y-%m-%d %H:%M:%S"),
        "event": "DATA_ANOMALY",
        "anomaly_count": len(anomalies),
        "anomalies": anomalies,
    }
    if raw_data:
        record["raw_snapshot"] = raw_data

    return write_log(record)


def _calculate_next_seq(filepath: str) -> int:
    """Count existing records in the file to determine current sequence number."""
    if not os.path.exists(filepath):
        return 0
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read().strip()
        if not content:
            return 0
        blocks = [b.strip() for b in content.split("\n\n") if b.strip()]
        return len(blocks)
    except Exception:
        return 0


def read_latest_log() -> Optional[Dict[str, Any]]:
    """Read the latest record from the current or most recent log file."""
    # 1. Try current hour log file first
    day_dir, filename = get_log_dir_and_filename()
    filepath = os.path.join(day_dir, filename)
    if os.path.exists(filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read().strip()
            if content:
                blocks = [b.strip() for b in content.split("\n\n") if b.strip()]
                if blocks:
                    return json.loads(blocks[-1])
        except Exception:
            pass

    # 2. Search backwards in LOG_BASE_DIR for the most recent log file
    if not os.path.exists(LOG_BASE_DIR):
        return None
    try:
        day_dirs = [d for d in os.listdir(LOG_BASE_DIR) if os.path.isdir(os.path.join(LOG_BASE_DIR, d))]
        if not day_dirs:
            return None
        day_dirs.sort(key=lambda d: [int(p) if p.isdigit() else 0 for p in d.split('.')])
        for d_name in reversed(day_dirs):
            sub_dir = os.path.join(LOG_BASE_DIR, d_name)
            files = [f for f in os.listdir(sub_dir) if f.endswith(".json")]
            if not files:
                continue
            files.sort(key=lambda f: os.path.getmtime(os.path.join(sub_dir, f)))
            for f_name in reversed(files):
                f_path = os.path.join(sub_dir, f_name)
                try:
                    with open(f_path, "r", encoding="utf-8") as f:
                        content = f.read().strip()
                    if content:
                        blocks = [b.strip() for b in content.split("\n\n") if b.strip()]
                        if blocks:
                            return json.loads(blocks[-1])
                except Exception:
                    continue
    except Exception:
        pass
    return None


if __name__ == "__main__":
    print("[api_logger Test]")
    sample_mcu = {
        "i2c_address": 0x20,
        "brand": "FREENOVE",
        "version": "20260729_V1.0",
        "hdd_5v": 1,
        "hdd_12v_all": [1, 1, 1, 1, 1],
        "hdd0_12v": 1, "hdd1_12v": 1, "hdd2_12v": 1, "hdd3_12v": 1, "hdd4_3v3": 1,
        "hdd_on_delay": 1000,
        "fan_mode": 1,
        "fan_frequency": 20000,
        "fan_duty": 100,
        "fan_speed": 3500,  # Intentionally abnormal (>3000)
        "fan_auto_temp_threshold": [25, 35, 45, 55, 65, 70],
        "fan_auto_duty_threshold": [40, 55, 96, 146, 212, 255],
        "schmitt_threshold": 1,
        "fan_check": 1,
        "case_temp": 32,
        "last_hdd_temp_set": 36,
        "voltage_vin": 12050,
        "voltage_12v": 12020,
        "voltage_5v": 5010,
        "voltage_pi": 5120,
        "voltage_mcu": 3300,
        "voltage_1v25": 1250,
    }
    sample_hdd = {"sdb": 30, "sdc": 30, "sdd": 31, "sde": 42, "sdf": 30}
    
    # Test anomaly detection
    anomalies = validate_telemetry(sample_mcu, sample_hdd, 42.5)
    print(f"Detected anomalies: {len(anomalies)}")
    for a in anomalies:
        print(f"  Anomaly: {a}")
    
    # Test lifecycle event log
    fpath = write_event_log("DAEMON_START", "task_expansion daemon started for testing")
    print(f"Lifecycle log written to: {fpath}")
    
    # Test anomaly write
    fpath = write_anomaly_log(anomalies)
    print(f"Anomaly log written to: {fpath}")
    
    # Test regular telemetry log
    rec = build_log_record(sample_mcu, sample_hdd, 42.5)
    fpath = write_log(rec)
    print(f"Regular telemetry log written to: {fpath}")
    print(f"Latest record read back: {read_latest_log()}")
