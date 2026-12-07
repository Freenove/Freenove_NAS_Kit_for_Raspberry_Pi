#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
web_expansion.py - Lightweight HTTP Server & REST API for Hardware Monitoring and Control
For Raspberry Pi NAS Kit (FNK0109)

Serves:
  - Route /monitor: Beautiful dark-themed Hardware Dashboard & Control Panel
  - GET  /api/status: Returns live hardware telemetry (MCU, CPU, Disks, Fans, Power)
  - GET  /api/config: Returns current expansion_config.json contents
  - POST /api/config: Validates and saves changes to expansion_config.json (preserving comments)
  - GET  /api/default_config: Returns factory default configuration
"""

import os
import sys
import json
import re
import time
import socket
import argparse
from http.server import HTTPServer, BaseHTTPRequestHandler
from socketserver import ThreadingMixIn
from typing import Dict, Any, Tuple, Optional

CODE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(CODE_DIR, "expansion_config.json")
STATUS_CACHE_DIR = "/var/run/fnk0109"
STATUS_CACHE_FILE = os.path.join(STATUS_CACHE_DIR, "status.json")
LOCAL_STATUS_FILE = os.path.join(CODE_DIR, "status.json")
WEB_DIR = os.path.join(CODE_DIR, "web")

# Factory default values matching expansion_config.json
DEFAULT_CONFIG = {
    "i2c_address": "0x20",
    "all_hdd_5v": 1,
    "all_hdd_12v": 1,
    "hdd0_12v": 1,
    "hdd1_12v": 1,
    "hdd2_12v": 1,
    "hdd3_12v": 1,
    "hdd4_3v3": 1,
    "hdd_on_delay": 1000,
    "hdd_temp_auto_write": 1,
    "fan_mode": 2,
    "fan_frequency": 20000,
    "fan_duty": 100,
    "fan_auto_temp_threshold": [25, 35, 45, 55, 65, 70],
    "fan_auto_duty_threshold": [40, 55, 96, 146, 212, 255],
    "fan_check": 1,
    "schmitt_threshold": 3,
    "save_flash": 0
}

# Validation bounds
FIELD_RULES = {
    "all_hdd_5v": (0, 1, int),
    "all_hdd_12v": (0, 1, int),
    "hdd0_12v": (0, 1, int),
    "hdd1_12v": (0, 1, int),
    "hdd2_12v": (0, 1, int),
    "hdd3_12v": (0, 1, int),
    "hdd4_3v3": (0, 1, int),
    "hdd_on_delay": (0, 10000, int),
    "hdd_temp_auto_write": (0, 1, int),
    "fan_mode": (0, 2, int),
    "fan_frequency": (0, 50000, int),
    "fan_duty": (0, 255, int),
    "fan_check": (0, 1, int),
    "schmitt_threshold": (0, 3, int),
    "save_flash": (0, 1, int),
}


def strip_json_comments(text: str) -> str:
    """Remove C-style and Python comments from json text."""
    def replacer(match):
        s = match.group(0)
        if s.startswith('/') or s.startswith('#'):
            return " "
        return s

    pattern = re.compile(
        r'//.*?$|/\*.*?\*/|#(?!["\']).*?$|"(?:\\.|[^\\"])*"',
        re.DOTALL | re.MULTILINE
    )
    return re.sub(pattern, replacer, text)


def load_raw_config() -> Tuple[Dict[str, Any], str]:
    """Read expansion_config.json, returning (parsed_dict, raw_text)."""
    if not os.path.exists(CONFIG_PATH):
        return DEFAULT_CONFIG.copy(), ""
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            raw = f.read()
        clean = strip_json_comments(raw)
        cfg = json.loads(clean)
        return cfg, raw
    except Exception as e:
        print(f"[ERROR] Failed to load config: {e}")
        return DEFAULT_CONFIG.copy(), ""


def save_config_preserving_comments(new_values: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Update expansion_config.json safely while keeping comments, alignment, and formatting intact.
    """
    if not os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                json.dump(new_values, f, indent=4, ensure_ascii=False)
            return True, "Config created"
        except Exception as e:
            return False, str(e)

    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            lines = f.readlines()

        updated_lines = []
        applied_keys = set()

        for line in lines:
            line_updated = False
            for key, val in new_values.items():
                m = re.match(r'^(\s*"([^"]+)"\s*:\s*)(.*)$', line)
                if not m or m.group(2) != key:
                    continue
                prefix, remainder = m.group(1), m.group(3)
                rem_strip = remainder.rstrip("\r\n").lstrip()
                if rem_strip.startswith('['):
                    close_idx = rem_strip.find(']')
                    after_val = rem_strip[close_idx + 1:] if close_idx != -1 else ""
                elif rem_strip.startswith('"'):
                    second_quote = rem_strip.find('"', 1)
                    after_val = rem_strip[second_quote + 1:] if second_quote != -1 else ""
                else:
                    m_lit = re.match(r'^[^\s,//]+(.*)$', rem_strip)
                    after_val = m_lit.group(1) if m_lit else ""

                after_strip = after_val.lstrip()
                has_comma = after_strip.startswith(',')
                trailing_comment = after_strip[1:].lstrip() if has_comma else after_strip

                if isinstance(val, str):
                    val_str = f'"{val}"'
                elif isinstance(val, bool):
                    val_str = "1" if val else "0"
                elif isinstance(val, list):
                    val_str = json.dumps(val)
                else:
                    val_str = str(val)

                comma_str = "," if (has_comma and key != "save_flash") else ""
                if trailing_comment:
                    prefix_val_comma = f"{prefix}{val_str}{comma_str}"
                    pad = " " * max(1, 60 - len(prefix_val_comma))
                    new_line = f"{prefix_val_comma}{pad}{trailing_comment}\n"
                elif has_comma:
                    new_line = f"{prefix}{val_str},\n"
                else:
                    new_line = f"{prefix}{val_str}\n"

                updated_lines.append(new_line)
                applied_keys.add(key)
                line_updated = True
                break

            if not line_updated:
                updated_lines.append(line)

        tmp_file = CONFIG_PATH + ".web_tmp"
        with open(tmp_file, "w", encoding="utf-8") as f:
            f.writelines(updated_lines)
        os.replace(tmp_file, CONFIG_PATH)
        return True, f"Successfully updated {len(applied_keys)} settings."
    except Exception as e:
        return False, f"Failed to save config: {e}"


LOG_BASE_DIR = os.path.join(CODE_DIR, "Logs")


def get_latest_log_timestamp() -> Optional[str]:
    """Find the most recent telemetry log timestamp from Code/Logs/."""
    if not os.path.exists(LOG_BASE_DIR):
        return None
    try:
        day_dirs = [d for d in os.listdir(LOG_BASE_DIR) if os.path.isdir(os.path.join(LOG_BASE_DIR, d))]
        if not day_dirs:
            return None
        # Sort day directories (e.g. 2026.9.20)
        day_dirs.sort(key=lambda d: [int(p) if p.isdigit() else 0 for p in d.split('.')])
        latest_day = os.path.join(LOG_BASE_DIR, day_dirs[-1])

        files = [f for f in os.listdir(latest_day) if f.endswith(".json")]
        if not files:
            return None
        files.sort(key=lambda f: os.path.getmtime(os.path.join(latest_day, f)))
        latest_file = os.path.join(latest_day, files[-1])

        # Try to read the last timestamp in this json file
        try:
            with open(latest_file, "r", encoding="utf-8") as lf:
                content = lf.read()
            matches = re.findall(r'"timestamp"\s*:\s*"([^"]+)"', content)
            if matches:
                return matches[-1]
        except Exception:
            pass

        mtime = os.path.getmtime(latest_file)
        return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(mtime))
    except Exception:
        return None


def get_live_status() -> Dict[str, Any]:
    """
    Fetch current hardware status from /var/run/fnk0109/status.json or fallback.
    Ensures i2c_address is formatted as hex (e.g. 0x21), version is fully exposed,
    and accurately tracks the last log recording time.
    """
    current_time_str = time.strftime("%Y-%m-%d %H:%M:%S")
    last_log_time = get_latest_log_timestamp()

    for path in (STATUS_CACHE_FILE, LOCAL_STATUS_FILE):
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict) and "mcu" in data:
                    mcu = data["mcu"]
                    # Format I2C address to hex string like 0x21
                    addr = mcu.get("i2c_address")
                    if isinstance(addr, int):
                        mcu["i2c_address"] = f"0x{addr:02X}"
                    elif isinstance(addr, str) and not addr.startswith("0x"):
                        try:
                            mcu["i2c_address"] = f"0x{int(addr):02X}"
                        except Exception:
                            pass
                    # Expose full firmware version
                    full_ver = mcu.get("version") or mcu.get("firmware_version")
                    if full_ver:
                        mcu["firmware_version"] = full_ver
                        mcu["version"] = full_ver

                    # Track last log time: only use actual recorded log time, never live clock
                    if "last_log_time" in data and data["last_log_time"]:
                        log_time_val = data["last_log_time"]
                    elif last_log_time:
                        log_time_val = last_log_time
                    else:
                        log_time_val = "--"

                    # Ensure auto thresholds are available and represent T0~T5 / D0~D5 range
                    cfg, _ = load_raw_config()
                    temps = mcu.get("fan_auto_temp_threshold") or cfg.get("fan_auto_temp_threshold")
                    duties = mcu.get("fan_auto_duty_threshold") or cfg.get("fan_auto_duty_threshold")
                    if isinstance(temps, list) and len(temps) >= 2:
                        mcu["fan_auto_temp_threshold"] = temps
                    if isinstance(duties, list) and len(duties) >= 2:
                        mcu["fan_auto_duty_threshold"] = duties
                    for k in ("fan_auto_temp_threshold", "fan_auto_duty_threshold", "schmitt_threshold"):
                        if k not in mcu or mcu[k] is None:
                            mcu[k] = cfg.get(k)

                    data["last_log_time"] = log_time_val
                    data["current_time"] = current_time_str

                    # Build disk_channels (0..4) with device node and real-time temperature
                    try:
                        import api_systemInfo
                        port_map = api_systemInfo.get_jmb585_port_map()
                    except Exception:
                        port_map = {}

                    active_temps = data.get("hdd_temps") if isinstance(data.get("hdd_temps"), dict) else {}
                    disk_channels = {}
                    for ch in range(5):
                        dev = port_map.get(ch)
                        t = active_temps.get(dev) if dev else None
                        disk_channels[str(ch)] = {
                            "channel": ch,
                            "dev": dev,
                            "temp": t,
                            "connected": (dev is not None)
                        }
                    data["disk_channels"] = disk_channels
                    return data
            except Exception:
                pass

    # Safe fallback if daemon cache is not yet generated: strictly report None for unread sensors
    cfg, _ = load_raw_config()
    cfg_addr = cfg.get("i2c_address", "0x20")
    if isinstance(cfg_addr, int):
        cfg_addr = f"0x{cfg_addr:02X}"

    # Query real CPU temperature if available
    real_cpu = None
    try:
        import api_systemInfo
        real_cpu = api_systemInfo.get_cpu_temperature()
    except Exception:
        pass

    return {
        "timestamp": current_time_str,
        "current_time": current_time_str,
        "last_log_time": last_log_time or "--",
        "mcu": {
            "i2c_address": cfg_addr,
            "brand": None,
            "firmware_version": None,
            "version": None,
            "last_update": current_time_str,
            "case_temp": None,
            "fan_speed": None,
            "fan_mode": cfg.get("fan_mode", 1),
            "fan_duty": cfg.get("fan_duty", 100),
            "fan_frequency": cfg.get("fan_frequency", 20000),
            "fan_check": cfg.get("fan_check", 1),
            "fan_auto_temp_threshold": cfg.get("fan_auto_temp_threshold", [25, 35, 45, 55, 65, 70]),
            "fan_auto_duty_threshold": cfg.get("fan_auto_duty_threshold", [40, 55, 96, 146, 212, 255]),
            "schmitt_threshold": cfg.get("schmitt_threshold", 3),
            "hdd_5v": cfg.get("all_hdd_5v", 1),
            "hdd0_12v": cfg.get("hdd0_12v", 1),
            "hdd1_12v": cfg.get("hdd1_12v", 1),
            "hdd2_12v": cfg.get("hdd2_12v", 1),
            "hdd3_12v": cfg.get("hdd3_12v", 1),
            "hdd4_3v3": cfg.get("hdd4_3v3", 1),
            "hdd_on_delay": cfg.get("hdd_on_delay", 1000),
            "last_hdd_temp_set": None,
            "voltage_vin": None,
            "voltage_12v": None,
            "voltage_5v": None,
            "voltage_pi": None,
            "voltage_mcu": None,
            "voltage_1v25": None
        },
        "hdd_temps": {},
        "max_hdd_temp": None,
        "cpu_temp": real_cpu
    }


class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True


class HardwareMonitorHandler(BaseHTTPRequestHandler):
    server_version = "FNK0109-Web/1.0"

    def log_message(self, format, *args):
        pass

    def send_json(self, status_code: int, data: Any):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed_path = self.path.split("?")[0]

        # 1. API: /api/status
        if parsed_path == "/api/status":
            status_data = get_live_status()
            self.send_json(200, status_data)
            return

        # 2. API: /api/config
        if parsed_path == "/api/config":
            cfg, _ = load_raw_config()
            self.send_json(200, {"success": True, "config": cfg})
            return

        # 3. API: /api/default_config
        if parsed_path == "/api/default_config":
            self.send_json(200, {"success": True, "default_config": DEFAULT_CONFIG})
            return

        # 4. Frontend Dashboard Routes: /monitor, /, /index.html, /hardware
        if parsed_path in ("/monitor", "/", "/index.html", "/hardware", "/hardware_monitor"):
            index_path = os.path.join(WEB_DIR, "index.html")
            if not os.path.exists(index_path):
                self.send_error(404, "Frontend file index.html not found.")
                return
            try:
                with open(index_path, "rb") as f:
                    content = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(content)))
                self.send_header("Cache-Control", "no-cache")
                self.end_headers()
                self.wfile.write(content)
            except Exception as e:
                self.send_error(500, f"Error serving index.html: {e}")
            return

        # 5. Static Assets in Code/web/
        rel_path = parsed_path.lstrip("/")
        if rel_path.startswith("monitor/"):
            rel_path = rel_path[len("monitor/"):]
        target_file = os.path.abspath(os.path.join(WEB_DIR, rel_path))

        # Path traversal guard
        if not target_file.startswith(os.path.abspath(WEB_DIR)):
            self.send_error(403, "Forbidden")
            return

        if os.path.isfile(target_file):
            content_types = {
                ".html": "text/html; charset=utf-8",
                ".css": "text/css; charset=utf-8",
                ".js": "application/javascript; charset=utf-8",
                ".svg": "image/svg+xml",
                ".png": "image/png",
                ".jpg": "image/jpeg",
                ".ico": "image/x-icon"
            }
            _, ext = os.path.splitext(target_file)
            ctype = content_types.get(ext.lower(), "application/octet-stream")

            try:
                with open(target_file, "rb") as f:
                    content = f.read()
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)
            except Exception as e:
                self.send_error(500, f"Error reading asset: {e}")
            return

        # Redirect any unknown paths under /monitor/ to /monitor
        if parsed_path.startswith("/monitor"):
            self.send_response(302)
            self.send_header("Location", "/monitor")
            self.end_headers()
            return

        self.send_error(404, "Page Not Found")

    def do_POST(self):
        parsed_path = self.path.split("?")[0]

        if parsed_path == "/api/config":
            try:
                content_len = int(self.headers.get("Content-Length", 0))
                if content_len == 0:
                    self.send_json(400, {"success": False, "error": "Empty request body"})
                    return
                body_raw = self.rfile.read(content_len).decode("utf-8")
                req_data = json.loads(body_raw)
            except Exception as e:
                self.send_json(400, {"success": False, "error": f"Invalid JSON body: {e}"})
                return

            if not isinstance(req_data, dict):
                self.send_json(400, {"success": False, "error": "JSON body must be an object"})
                return

            sanitized: Dict[str, Any] = {}
            validation_errors = []

            for k, val in req_data.items():
                if k not in FIELD_RULES:
                    continue
                min_v, max_v, vtype = FIELD_RULES[k]
                try:
                    casted = vtype(val)
                    if min_v is not None and casted < min_v:
                        validation_errors.append(f"{k} value {casted} is below minimum {min_v}")
                    elif max_v is not None and casted > max_v:
                        validation_errors.append(f"{k} value {casted} exceeds maximum {max_v}")
                    else:
                        sanitized[k] = casted
                except (ValueError, TypeError):
                    validation_errors.append(f"{k} has invalid type, expected {vtype.__name__}")

            # Cross-field constraints: merge with current config to prevent partial payload bypass
            curr_cfg, _ = load_raw_config()

            # 6-node auto thresholds monotonic validation (2nd line of defense)
            if "fan_auto_temp_threshold" in req_data:
                raw_t = req_data["fan_auto_temp_threshold"]
                if not isinstance(raw_t, (list, tuple)) or len(raw_t) != 6:
                    validation_errors.append("fan_auto_temp_threshold must be an array of 6 integers")
                else:
                    try:
                        clean_t = [int(x) for x in raw_t]
                        for i in range(6):
                            if clean_t[i] < 20 or clean_t[i] > 80:
                                validation_errors.append(f"Temperature node T{i} ({clean_t[i]}°C) must be between 20 and 80°C")
                                break
                        for i in range(5):
                            if clean_t[i] >= clean_t[i + 1]:
                                validation_errors.append(f"Temperature node T{i} ({clean_t[i]}°C) must be strictly less than T{i+1} ({clean_t[i+1]}°C)")
                                break
                        sanitized["fan_auto_temp_threshold"] = clean_t
                    except (ValueError, TypeError):
                        validation_errors.append("fan_auto_temp_threshold contains invalid integers")

            if "fan_auto_duty_threshold" in req_data:
                raw_d = req_data["fan_auto_duty_threshold"]
                if not isinstance(raw_d, (list, tuple)) or len(raw_d) != 6:
                    validation_errors.append("fan_auto_duty_threshold must be an array of 6 integers")
                else:
                    try:
                        clean_d = [int(x) for x in raw_d]
                        for i in range(6):
                            if clean_d[i] < 0 or clean_d[i] > 255:
                                validation_errors.append(f"Duty node D{i} ({clean_d[i]}) must be between 0 and 255")
                                break
                        for i in range(5):
                            if clean_d[i] > clean_d[i + 1]:
                                validation_errors.append(f"Duty node D{i} ({clean_d[i]}) must be <= D{i+1} ({clean_d[i+1]})")
                                break
                        sanitized["fan_auto_duty_threshold"] = clean_d
                    except (ValueError, TypeError):
                        validation_errors.append("fan_auto_duty_threshold contains invalid integers")

            if validation_errors:
                self.send_json(422, {"success": False, "errors": validation_errors})
                return

            ok, msg = save_config_preserving_comments(sanitized)
            if ok:
                # Direct hardware sync to MCU:
                # Directly send changed registers and REG_SAVE_FLASH to MCU over I2C immediately
                try:
                    import api_expansion
                    merged_cfg = curr_cfg.copy()
                    merged_cfg.update(sanitized)
                    api_expansion.apply_changes(merged_cfg, sanitized, allow_save_flash=True, config_path=CONFIG_PATH)
                except Exception as e:
                    print(f"[WARN] Direct MCU hardware dispatch failed: {e}")

                refreshed, _ = load_raw_config()
                self.send_json(200, {
                    "success": True,
                    "message": msg,
                    "applied_settings": sanitized,
                    "config": refreshed
                })
            else:
                self.send_json(500, {"success": False, "error": msg})
            return

        self.send_error(404, "Endpoint Not Found")


def run_server(host: str = "0.0.0.0", port: int = 8088):
    os.makedirs(WEB_DIR, exist_ok=True)
    server_address = (host, port)
    httpd = ThreadedHTTPServer(server_address, HardwareMonitorHandler)
    print("=" * 60)
    print("Freenove NAS Kit Web Monitor & Settings Server (FNK0109)")
    print(f"Listening on: http://{host}:{port}/monitor")
    print(f"Web Root:     {WEB_DIR}")
    print(f"Config File:  {CONFIG_PATH}")
    print("=" * 60)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[INFO] Web server shutting down gracefully...")
        httpd.server_close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Freenove NAS Kit Web Hardware Monitor")
    parser.add_argument("--host", default="0.0.0.0", help="Binding IP address (default: 0.0.0.0)")
    parser.add_argument("--port", type=int, default=8088, help="Port to listen on (default: 8088)")
    args = parser.parse_args()
    run_server(args.host, args.port)
