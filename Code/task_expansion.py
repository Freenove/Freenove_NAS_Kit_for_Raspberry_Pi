#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
task_expansion.py - Main Background Expansion Controller Daemon
For Raspberry Pi 5 NAS Case (FNK0109)

Responsibilities:
1. Sync configuration: checks expansion_config.json every 3 seconds, sends changed keys to MCU
2. Handle Flash persistence: if save_flash == 1, triggers MCU flash save and resets save_flash to 0
3. 100ms Max HDD Temp Sync: feeds max HDD temperature to MCU every 100ms when hdd_temp_auto_write == 1
4. Periodic logging: writes structured JSON telemetry every 1 minute into daily/hourly log files
5. Anomaly monitoring: checks telemetry against physical scopes (e.g. fan speed 0~3000 RPM) and logs anomalies
6. Lifecycle event logging: records daemon start, stop, and abnormal exit events in log files
7. Shared status cache: writes /var/run/fnk0109/status.json for instant WebUI access without I2C lock contention
"""

import os
import sys
import time
import json
import signal
import copy
import traceback
import atexit
import threading
from typing import Dict, Any, Optional, List

import api_expansion
import api_systemInfo
import api_logger

# ==================== Paths & Timers ====================
CODE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE = os.path.join(CODE_DIR, "expansion_config.json")
STATUS_CACHE_DIR = "/var/run/fnk0109"
STATUS_CACHE_FILE = os.path.join(STATUS_CACHE_DIR, "status.json")
LOCAL_STATUS_FILE = os.path.join(CODE_DIR, "status.json")

I2C_LOOP_INTERVAL = 0.5         # Main loop sleep interval (seconds)
CONFIG_CHECK_INTERVAL = 3.0     # Check expansion_config.json every 3s
LOG_INTERVAL = 60.0             # Write JSON log every 1 minute (60s)
HDD_MCU_SYNC_INTERVAL = 0.1     # 100ms sync interval to MCU when hdd_temp_auto_write == 1

# ==================== Shared State ====================
_running = True
_hdd_temp_cache: Dict[str, Optional[int]] = {}
_hdd_temp_lock = threading.Lock()
_current_config: Dict[str, Any] = {}
_config_lock = threading.Lock()
_daemon_stopped_logged = False
_last_written_log_time: Optional[str] = None
_last_anomaly_signatures: set = set()
_last_anomaly_log_time: float = 0.0


try:
    import fcntl
except ImportError:
    fcntl = None

PID_LOCK_FILE = "/var/run/fnk0109/task_expansion.pid"
FALLBACK_PID_LOCK_FILE = "/tmp/fnk0109_task_expansion.pid"
_pid_lock_fd = None


def acquire_pid_lock():
    """Ensure only ONE instance of task_expansion can run simultaneously."""
    global _pid_lock_fd
    if fcntl is None:
        return
    for lock_path in (PID_LOCK_FILE, FALLBACK_PID_LOCK_FILE):
        try:
            os.makedirs(os.path.dirname(lock_path), exist_ok=True)
            _pid_lock_fd = open(lock_path, "a+")
            fcntl.flock(_pid_lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            _pid_lock_fd.seek(0)
            _pid_lock_fd.truncate()
            _pid_lock_fd.write(f"{os.getpid()}\n")
            _pid_lock_fd.flush()
            return
        except (IOError, BlockingIOError):
            print(f"[FATAL] Another instance of task_expansion is already running (locked {lock_path}). Exiting.")
            sys.exit(0)
        except Exception:
            continue


def signal_handler(signum, frame):
    """Handle termination signals gracefully and log stop event."""
    global _running, _daemon_stopped_logged
    sig_name = "SIGINT" if signum == signal.SIGINT else ("SIGTERM" if signum == signal.SIGTERM else str(signum))
    print(f"\n[INFO] Received signal {sig_name}, stopping task_expansion daemon...")
    if not _daemon_stopped_logged:
        try:
            api_logger.write_event_log("DAEMON_STOP", f"task_expansion daemon received {sig_name}, stopping gracefully")
            _daemon_stopped_logged = True
        except Exception:
            pass
    _running = False


def hdd_temp_mcu_sync_worker():
    """Fast 100ms worker thread: sends max HDD temperature to MCU via I2C every 100ms when enabled."""
    global _running, _hdd_temp_cache, _current_config
    print("[INFO] MCU 100ms HDD temperature sync worker started.")
    while _running:
        try:
            with _config_lock:
                cfg = _current_config.copy()
            auto_enabled = cfg.get("hdd_temp_auto_write", 1)
            # Enabled when 1, True, or '1'
            if auto_enabled in (1, True, "1", "true", "on"):
                with _hdd_temp_lock:
                    max_hdd = api_systemInfo.get_max_hdd_temp(_hdd_temp_cache)
                if max_hdd is not None:
                    api_expansion.write_hdd_temp_threshold(max_hdd)
        except Exception as e:
            pass

        time.sleep(HDD_MCU_SYNC_INTERVAL)


def update_status_cache(mcu_data: Dict[str, Any], hdd_temps: Dict[str, Optional[int]],
                        cpu_temp: Optional[float]):
    """Update shared status JSON cache for WebUI and monitoring."""
    status_payload = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "last_log_time": _last_written_log_time,
        "mcu": mcu_data,
        "hdd_temps": hdd_temps,
        "max_hdd_temp": api_systemInfo.get_max_hdd_temp(hdd_temps),
        "cpu_temp": cpu_temp,
    }
    json_str = json.dumps(status_payload, ensure_ascii=False, indent=2)

    # Write to /var/run/fnk0109/status.json if accessible
    try:
        os.makedirs(STATUS_CACHE_DIR, exist_ok=True)
        tmp_path = STATUS_CACHE_FILE + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            f.write(json_str)
        os.replace(tmp_path, STATUS_CACHE_FILE)
    except Exception:
        pass

    # Also keep local status.json in Code/
    try:
        tmp_local = LOCAL_STATUS_FILE + ".tmp"
        with open(tmp_local, "w", encoding="utf-8") as f:
            f.write(json_str)
        os.replace(tmp_local, LOCAL_STATUS_FILE)
    except Exception:
        pass


def check_and_log_anomalies(mcu_data: Dict[str, Any], hdd_temps: Dict[str, Any], cpu_temp: Optional[float]):
    """Check for out-of-range telemetry anomalies and log when detected, with transient jitter debouncing."""
    global _last_anomaly_signatures, _last_anomaly_log_time
    now = time.time()
    anomalies = api_logger.validate_telemetry(mcu_data, hdd_temps, cpu_temp)
    if not anomalies:
        _last_anomaly_signatures = set()
        return

    # Transient jitter debouncing: if anomalies detected, re-read MCU telemetry immediately to confirm
    time.sleep(0.005)
    fresh_mcu = api_expansion.read_all_data()
    fresh_mcu["last_hdd_temp_set"] = mcu_data.get("last_hdd_temp_set")
    confirmed_anomalies = api_logger.validate_telemetry(fresh_mcu, hdd_temps, cpu_temp)
    if not confirmed_anomalies:
        # Transient glitch recovered upon immediate re-read; update mcu_data in place and suppress anomaly log
        mcu_data.update(fresh_mcu)
        _last_anomaly_signatures = set()
        return

    # Anomaly confirmed persistent; proceed to log
    anomalies = confirmed_anomalies
    current_signatures = {f"{a.get('field')}:{a.get('value')}" for a in anomalies}
    if current_signatures != _last_anomaly_signatures or (now - _last_anomaly_log_time >= 60.0):
        _last_anomaly_signatures = current_signatures
        _last_anomaly_log_time = now
        try:
            written = api_logger.write_anomaly_log(anomalies, raw_data={
                "fan_speed": fresh_mcu.get("fan_speed"),
                "fan_duty": fresh_mcu.get("fan_duty"),
                "case_temp": fresh_mcu.get("case_temp"),
                "cpu_temp": cpu_temp,
                "hdd_temps": hdd_temps,
                "voltages": {
                    "vin": fresh_mcu.get("voltage_vin"),
                    "hdd_12v": fresh_mcu.get("voltage_12v"),
                    "hdd_5v": fresh_mcu.get("voltage_5v"),
                    "pi": fresh_mcu.get("voltage_pi"),
                    "mcu": fresh_mcu.get("voltage_mcu"),
                    "core_1v25": fresh_mcu.get("voltage_1v25"),
                }
            })
            print(f"[ANOMALY] Logged {len(anomalies)} out-of-range anomalies -> {os.path.basename(written)}")
        except Exception as e:
            print(f"[ERROR] Failed to log anomalies: {e}")


def main():
    global _running, _current_config, _daemon_stopped_logged, _hdd_temp_cache

    # Enforce single instance execution
    acquire_pid_lock()

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    print("=" * 60)
    print("Freenove NAS Case Expansion Controller Daemon (task_expansion)")
    print(f"Config File: {CONFIG_FILE}")
    print("=" * 60)

    # 1. Log Daemon Startup Event
    try:
        api_logger.write_event_log("DAEMON_START", "task_expansion daemon started successfully")
    except Exception as e:
        print(f"[WARN] Failed to write startup log: {e}")

    # 2. Load initial configuration
    cfg, last_mtime = api_expansion.load_config(CONFIG_FILE)
    if cfg is None:
        err_msg = "Cannot load expansion_config.json. Exiting."
        print(f"[ERROR] {err_msg}")
        api_logger.write_event_log("DAEMON_ERROR", err_msg)
        sys.exit(1)

    # 3. Init I2C
    if not api_expansion.iic_init():
        print("[WARN] I2C bus connection failed on startup. Will keep retrying...")

    # 4. Sync live MCU data into expansion_config.json on startup (do NOT write downward to MCU)
    try:
        if api_expansion.sync_mcu_to_config(CONFIG_FILE):
            print("[INFO] Successfully synced MCU hardware configuration to expansion_config.json")
            refreshed_cfg, refreshed_mtime = api_expansion.load_config(CONFIG_FILE)
            if refreshed_cfg:
                cfg = refreshed_cfg
                last_mtime = refreshed_mtime
    except Exception as e:
        print(f"[WARN] Failed to sync MCU data to expansion_config.json: {e}")

    with _config_lock:
        _current_config = copy.deepcopy(cfg)
    last_cfg = copy.deepcopy(cfg)

    # 5. Initialize HDD temperatures via zero-wake direct probe
    try:
        init_temps = api_systemInfo.get_hdd_temperatures()
        if init_temps:
            with _hdd_temp_lock:
                _hdd_temp_cache = init_temps
        print(f"[INFO] Initial HDD temperature probe: {api_systemInfo.format_hdd_temps(_hdd_temp_cache)}")
    except Exception as e:
        print(f"[WARN] Initial HDD temp probe exception: {e}")

    # Start 100ms MCU sync worker thread (sends max HDD temp to MCU hardware)
    t_hdd_sync = threading.Thread(target=hdd_temp_mcu_sync_worker, daemon=True)
    t_hdd_sync.start()

    last_config_check = time.time()
    next_log_time = 0.0  # Trigger first log immediately after initial telemetry read, then align to wall-clock minute

    try:
        init_log = api_logger.read_latest_log()
        if init_log and "timestamp" in init_log:
            _last_written_log_time = init_log["timestamp"]
    except Exception:
        pass

    print(f"[INFO] Started: Config sync every {CONFIG_CHECK_INTERVAL}s, Telemetry log every {LOG_INTERVAL}s (minute-aligned), MCU HDD sync every {int(HDD_MCU_SYNC_INTERVAL*1000)}ms")

    try:
        while _running:
            try:
                now = time.time()

                # Read MCU telemetry
                mcu_data = api_expansion.read_all_data()
                cpu_temp = api_systemInfo.get_cpu_temperature()

                with _hdd_temp_lock:
                    cached_hdd = _hdd_temp_cache.copy()

                max_hdd = api_systemInfo.get_max_hdd_temp(cached_hdd)
                mcu_data["last_hdd_temp_set"] = max_hdd

                # Update shared status cache for WebUI
                update_status_cache(mcu_data, cached_hdd, cpu_temp)

                # Check for out-of-range data anomalies
                check_and_log_anomalies(mcu_data, cached_hdd, cpu_temp)

                # A. Check configuration every 3s
                if now - last_config_check >= CONFIG_CHECK_INTERVAL:
                    new_cfg, new_mtime = api_expansion.load_config(CONFIG_FILE)
                    if new_cfg is not None:
                        if new_mtime != last_mtime or new_cfg != last_cfg:
                            changes = api_expansion.config_content_changed(last_cfg, new_cfg)
                            if changes:
                                api_expansion.apply_changes(new_cfg, changes, allow_save_flash=True, config_path=CONFIG_FILE)
                                # Reload config in case save_flash was reset to 0
                                refreshed_cfg, refreshed_mtime = api_expansion.load_config(CONFIG_FILE)
                                if refreshed_cfg:
                                    cfg = refreshed_cfg
                                    last_cfg = copy.deepcopy(refreshed_cfg)
                                    last_mtime = refreshed_mtime
                                else:
                                    cfg = new_cfg
                                    last_cfg = copy.deepcopy(new_cfg)
                                    last_mtime = new_mtime
                            else:
                                last_mtime = new_mtime

                            with _config_lock:
                                _current_config = copy.deepcopy(cfg)

                        # Enforce fan_duty sync in manual mode if MCU live duty mismatches config duty
                        if new_cfg.get("fan_mode", 1) == 1:
                            cfg_duty = new_cfg.get("fan_duty")
                            mcu_duty = mcu_data.get("fan_duty")
                            if cfg_duty is not None and mcu_duty is not None and mcu_duty != cfg_duty:
                                print(f"[WARN] Manual fan_duty mismatch (MCU: {mcu_duty}, Config: {cfg_duty}). Re-syncing...")
                                api_expansion.write_fan_duty(cfg_duty)
                    last_config_check = now

                # B. Write structured JSON telemetry log every 1 minute (wall-clock minute aligned)
                if now >= next_log_time:
                    try:
                        # Fetch zero-wake real-time disk temperatures before writing 1-minute log
                        live_temps = api_systemInfo.get_hdd_temperatures()
                        if live_temps:
                            with _hdd_temp_lock:
                                _hdd_temp_cache.update(live_temps)
                                cached_hdd = _hdd_temp_cache.copy()

                        rec = api_logger.build_log_record(mcu_data, cached_hdd, cpu_temp)
                        written_file = api_logger.write_log(rec)
                        if written_file:
                            _last_written_log_time = rec.get("timestamp")
                            print(f"[LOG] {time.strftime('%Y-%m-%d %H:%M:%S')} - Log written (seq={rec.get('seq')}) -> {os.path.basename(written_file)}")
                    except Exception as e:
                        print(f"[ERROR] Failed to record telemetry log: {e}")
                    next_log_time = (int(now // LOG_INTERVAL) + 1) * LOG_INTERVAL

            except Exception as e:
                print(f"[ERROR] Main loop iteration error: {e}")

            time.sleep(I2C_LOOP_INTERVAL)

    except Exception as e:
        tb = traceback.format_exc()
        print(f"[FATAL] Daemon unhandled exception: {e}\n{tb}")
        try:
            api_logger.write_event_log("DAEMON_ERROR", f"Fatal unhandled exception: {e}", {"traceback": tb})
        except Exception:
            pass
        raise
    finally:
        if not _daemon_stopped_logged:
            try:
                api_logger.write_event_log("DAEMON_STOP", "task_expansion daemon exited")
                _daemon_stopped_logged = True
            except Exception:
                pass
        api_expansion.iic_close()
        print("[INFO] task_expansion daemon stopped.")


if __name__ == "__main__":
    main()
