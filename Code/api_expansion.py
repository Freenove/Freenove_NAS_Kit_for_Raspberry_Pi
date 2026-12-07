#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
api_expansion.py - I2C Expansion Board & MCU Communication API
For Raspberry Pi 5 NAS Case (FNK0109)
Matched MCU Firmware: STC8H8K64U_for_FNK0109_V1.0.3

Features:
- Low-level I2C read/write register communication
- High-level get/set functions for HDD power, fan, temperature, thresholds
- Configuration loader, comparator, and MCU sync
- Automatic Flash saving and save_flash reset back to 0
"""

import os
import sys
import json
import re
import time
import copy
import threading
from typing import Dict, Any, Optional, Tuple, List

try:
    from smbus2 import SMBus
except Exception:
    try:
        from smbus import SMBus
    except Exception:
        SMBus = None

# ==================== Default Config Path ====================
DEFAULT_CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expansion_config.json")

# ==================== I2C Address Config ====================
I2C_DEVICE_ADDRESS = 0x20       # Default MCU I2C slave address

# ==================== Write Registers (0x00 - 0x10) ====================
REG_I2C_ADDRESS                 = 0x00  # Set I2C address (requires unlock sequence 0xAA 0xBB <addr>)
REG_ALL_HDD_5V                  = 0x01  # Set all HDD 5V power switch (0=OFF, 1=ON)
REG_ALL_HDD                     = 0x02  # Set all HDD 12V power switch (0=OFF, 1=ON)
REG_HDD0_12V                    = 0x03  # Set HDD0 12V power switch
REG_HDD1_12V                    = 0x04  # Set HDD1 12V power switch
REG_HDD2_12V                    = 0x05  # Set HDD2 12V power switch
REG_HDD3_12V                    = 0x06  # Set HDD3 12V power switch
REG_HDD4_3V3                    = 0x07  # Set HDD4 3V3 power switch
REG_HDD_ON_DELAY                = 0x08  # Set HDD power-on delay (16-bit little endian, 0~10000ms)
REG_HDD_TEMP                    = 0x09  # Set HDD temperature threshold (-20~60°C)
REG_FAN_MODE                    = 0x0A  # Set fan mode (0=Close, 1=Manual, 2=Auto)
REG_FAN_FREQUENCY               = 0x0B  # Set fan frequency (32-bit little endian, 0~50000 Hz)
REG_FAN_DUTY                    = 0x0C  # Set fan duty (0~255)
REG_FAN_AUTO_TEMP_THRESHOLD     = 0x0D  # Set fan auto mode temp nodes [T0..T5] (6 bytes)
REG_FAN_AUTO_DUTY_THRESHOLD     = 0x0E  # Set fan auto mode duty nodes [D0..D5] (6 bytes)
REG_FAN_CHECK                   = 0x0F  # Trigger fan self-check (1=Start)
REG_SCHMITT_THRESHOLD           = 0x10  # Set Schmitt trigger threshold (0~3°C)

# ==================== Read Registers (0xE6 - 0xFF) ====================
REG_I2C_ADDRESS_READ            = 0xE6  # Read I2C address
REG_VOLTAGE_VIN_READ            = 0xE7  # Read VIN voltage (2 bytes, mV, big-endian)
REG_VOLTAGE_12V_READ            = 0xE8  # Read HDD 12V voltage (2 bytes, mV, big-endian)
REG_VOLTAGE_5V_READ             = 0xE9  # Read HDD 5V voltage (2 bytes, mV, big-endian)
REG_VOLTAGE_PI_READ             = 0xEA  # Read Raspberry Pi voltage (2 bytes, mV, big-endian)
REG_VOLTAGE_MCU_READ            = 0xEB  # Read MCU reference voltage (2 bytes, mV, big-endian)
REG_VOLTAGE_1V25_READ           = 0xEC  # Read Core 1.25V voltage (2 bytes, mV, big-endian)
REG_ALL_HDD_5V_READ             = 0xED  # Read all HDD 5V power status
REG_ALL_HDD_READ                = 0xEE  # Read all HDD 12V power status (5 bytes)
REG_HDD0_12V_READ               = 0xEF  # Read HDD0 12V power status
REG_HDD1_12V_READ               = 0xF0  # Read HDD1 12V power status
REG_HDD2_12V_READ               = 0xF1  # Read HDD2 12V power status
REG_HDD3_12V_READ               = 0xF2  # Read HDD3 12V power status
REG_HDD4_3V3_READ               = 0xF3  # Read HDD4 3V3 power status
REG_HDD_ON_DELAY_READ           = 0xF4  # Read HDD power-on delay (2 bytes)
REG_FAN_MODE_READ               = 0xF5  # Read fan mode
REG_FAN_FREQUENCY_READ          = 0xF6  # Read fan frequency (4 bytes)
REG_FAN_DUTY_READ               = 0xF7  # Read fan duty
REG_FAN_SPEED_READ              = 0xF8  # Read fan speed (2 bytes, RPM)
REG_FAN_AUTO_TEMP_THRESHOLD_READ = 0xF9  # Read fan auto mode temp nodes (6 bytes)
REG_FAN_AUTO_DUTY_THRESHOLD_READ = 0xFA  # Read fan auto mode duty nodes (6 bytes)
REG_SCHMITT_THRESHOLD_READ      = 0xFB  # Read Schmitt trigger threshold
REG_CASE_TEMP_READ              = 0xFC  # Read case temperature
REG_BRAND_READ                  = 0xFD  # Read brand string (9 bytes)
REG_VERSION_READ                = 0xFE  # Read version string (14 bytes)
REG_SAVE_FLASH                  = 0xFF  # Save config to MCU internal Flash

STRING_BRAND_LENGTH = 9
STRING_VERSION_LENGTH = 14

bus: Any = None
_i2c_lock = threading.Lock()
_last_hdd_temp_set: Optional[int] = None
_last_fan_check_set: int = 1


# ==================== I2C Driver Functions ====================

def check_i2c_device() -> bool:
    """Check if /dev/i2c-1 exists."""
    return os.path.exists('/dev/i2c-1')


def iic_init() -> bool:
    """Initialize I2C SMBus connection."""
    global bus
    if not check_i2c_device():
        print("[ERROR] I2C device not found: /dev/i2c-1. Please enable I2C via raspi-config.")
        return False
    if SMBus is None:
        print("[ERROR] SMBus module not available. Install python3-smbus2 or python3-smbus.")
        return False
    try:
        with _i2c_lock:
            if bus is None:
                bus = SMBus(1)
        return True
    except Exception as e:
        print(f"[ERROR] I2C init failed: {e}")
        return False


def iic_close() -> None:
    """Close I2C SMBus connection."""
    global bus
    with _i2c_lock:
        if bus is not None:
            try:
                bus.close()
            except Exception:
                pass
            bus = None


def _iic_write(reg: int, value: int) -> bool:
    """Low-level write single byte to MCU register (thread-safe)."""
    global bus
    if bus is None and not iic_init():
        return False
    try:
        with _i2c_lock:
            bus.write_byte_data(I2C_DEVICE_ADDRESS, reg, value & 0xFF)
            time.sleep(0.001)
        return True
    except Exception as e:
        print(f"[ERROR] Write reg 0x{reg:02X} failed: {e}")
        return False


def _iic_write_bytes(reg: int, values: List[int]) -> bool:
    """Low-level write multiple bytes to MCU register (thread-safe)."""
    global bus
    if bus is None and not iic_init():
        return False
    try:
        with _i2c_lock:
            bus.write_i2c_block_data(I2C_DEVICE_ADDRESS, reg, [v & 0xFF for v in values])
            time.sleep(0.001)
        return True
    except Exception as e:
        print(f"[ERROR] Write block reg 0x{reg:02X} failed: {e}")
        return False


def _iic_read(reg: int, max_retries: int = 2) -> Optional[int]:
    """Low-level read single byte from MCU register with 0xFF glitch retry (thread-safe)."""
    global bus
    if bus is None and not iic_init():
        return None
    for attempt in range(max_retries + 1):
        try:
            with _i2c_lock:
                val = bus.read_byte_data(I2C_DEVICE_ADDRESS, reg)
            # If val is 0xFF (MCU unready default) and retry attempts remain, wait 2ms and retry
            if val == 0xFF and attempt < max_retries:
                time.sleep(0.002)
                continue
            return val
        except Exception:
            if attempt < max_retries:
                time.sleep(0.002)
                continue
            return None
    return None


def _iic_read_bytes(reg: int, length: int, max_retries: int = 2) -> Optional[List[int]]:
    """Low-level read multiple bytes from MCU register with 0xFF glitch retry (thread-safe)."""
    global bus
    if bus is None and not iic_init():
        return None
    for attempt in range(max_retries + 1):
        try:
            with _i2c_lock:
                data = bus.read_i2c_block_data(I2C_DEVICE_ADDRESS, reg, length)
            # If all bytes are 0xFF (MCU unready default) and retry attempts remain, wait 2ms and retry
            if data and all(b == 0xFF for b in data) and attempt < max_retries:
                time.sleep(0.002)
                continue
            return data
        except Exception:
            if attempt < max_retries:
                time.sleep(0.002)
                continue
            return None
    return None


# ==================== Scope & Range Definitions ====================
CONFIG_SCHEMA = {
    "i2c_address": {
        "type": "hex",
        "min": 0x00,
        "max": 0xFF,
        "default": "0x20"
    },
    "all_hdd_5v": {
        "type": "bool",
        "default": 1
    },
    "all_hdd_12v": {
        "type": "bool",
        "default": 1
    },
    "hdd0_12v": {
        "type": "bool",
        "default": 1
    },
    "hdd1_12v": {
        "type": "bool",
        "default": 1
    },
    "hdd2_12v": {
        "type": "bool",
        "default": 1
    },
    "hdd3_12v": {
        "type": "bool",
        "default": 1
    },
    "hdd4_3v3": {
        "type": "bool",
        "default": 1
    },
    "hdd_on_delay": {
        "type": "int",
        "min": 0,
        "max": 10000,
        "default": 1000
    },
    "hdd_temp_auto_write": {
        "type": "bool",
        "default": 1
    },
    "fan_mode": {
        "type": "int",
        "min": 0,
        "max": 2,
        "default": 2
    },
    "fan_frequency": {
        "type": "int",
        "min": 0,
        "max": 50000,
        "default": 20000
    },
    "fan_duty": {
        "type": "int",
        "min": 0,
        "max": 255,
        "default": 100
    },
    "fan_auto_temp_threshold": {
        "type": "list_int",
        "length": 6,
        "min": 0,
        "max": 100,
        "default": [25, 35, 45, 55, 65, 70]
    },
    "fan_auto_duty_threshold": {
        "type": "list_int",
        "length": 6,
        "min": 0,
        "max": 255,
        "default": [40, 55, 96, 146, 212, 255]
    },
    "fan_check": {
        "type": "bool",
        "default": 1
    },
    "schmitt_threshold": {
        "type": "int",
        "min": 0,
        "max": 3,
        "default": 3
    },
    "save_flash": {
        "type": "int",
        "min": 0,
        "max": 1,
        "default": 0
    }
}


def sanitize_config_value(key: str, val: Any) -> Any:
    """
    Strictly validate and clamp a configuration value to its defined scope.
    - Bool fields (e.g. all_hdd_5v): accepts 0 or 1, any other value defaults to schema default (1)
    - Int fields with bounds (e.g. hdd_on_delay): values below min clamp to min, above max clamp to max
    """
    schema = CONFIG_SCHEMA.get(key)
    if not schema:
        return val

    stype = schema.get("type")
    default = schema.get("default")

    if stype == "bool":
        if isinstance(val, bool):
            return 1 if val else 0
        if isinstance(val, (int, float)):
            int_val = int(val)
            return int_val if int_val in (0, 1) else default
        if isinstance(val, str):
            clean_s = val.strip().lower()
            if clean_s in ("0", "false", "off", "disable", "no"):
                return 0
            if clean_s in ("1", "true", "on", "enable", "yes"):
                return 1
            return default
        return default

    elif stype == "int":
        try:
            int_val = int(val)
        except (ValueError, TypeError):
            int_val = default

        min_v = schema.get("min")
        max_v = schema.get("max")
        if min_v is not None and int_val < min_v:
            int_val = min_v
        if max_v is not None and int_val > max_v:
            int_val = max_v
        return int_val

    elif stype == "hex":
        try:
            addr = int(val, 0) if isinstance(val, str) else int(val)
            min_v = schema.get("min", 0x00)
            max_v = schema.get("max", 0xFF)
            addr = max(min_v, min(max_v, addr))
            return f"0x{addr:02X}"
        except Exception:
            return default

    elif stype == "list_int":
        if not isinstance(val, (list, tuple)):
            return list(default) if isinstance(default, list) else default
        req_len = schema.get("length", 6)
        if len(val) != req_len:
            return list(default) if isinstance(default, list) else default
        min_v = schema.get("min", 0)
        max_v = schema.get("max", 255)
        res = []
        for item in val:
            try:
                iv = int(item)
                res.append(max(min_v, min(max_v, iv)))
            except (ValueError, TypeError):
                return list(default) if isinstance(default, list) else default
        return res

    return val


def sanitize_all_config(cfg: Dict[str, Any]) -> Dict[str, Any]:
    """Validate and sanitize entire config dictionary, enforcing boundary and relationship constraints."""
    sanitized = {}
    for k, v in cfg.items():
        sanitized[k] = sanitize_config_value(k, v)

    # 1. fan_auto_temp_threshold monotonic validation
    if "fan_auto_temp_threshold" in sanitized and isinstance(sanitized["fan_auto_temp_threshold"], list):
        t_arr = sanitized["fan_auto_temp_threshold"]
        schmitt = sanitized.get("schmitt_threshold", 3)
        for i in range(len(t_arr) - 1):
            if t_arr[i] + schmitt > t_arr[i + 1]:
                t_arr[i + 1] = t_arr[i] + schmitt + 1

    # 2. fan_auto_duty_threshold monotonic non-decreasing validation
    if "fan_auto_duty_threshold" in sanitized and isinstance(sanitized["fan_auto_duty_threshold"], list):
        d_arr = sanitized["fan_auto_duty_threshold"]
        for i in range(len(d_arr) - 1):
            if d_arr[i] > d_arr[i + 1]:
                d_arr[i + 1] = d_arr[i]

    return sanitized


def parse_value(val: Any) -> int:
    """Convert input to integer, supporting hex string (e.g. '0x20') and booleans."""
    if isinstance(val, bool):
        return 1 if val else 0
    if isinstance(val, str):
        return int(val, 0)
    return int(val)


# ==================== Write API Functions ====================

def write_i2c_address(value: Any) -> bool:
    """Change MCU I2C slave address. Requires unlock sequence 0xAA 0xBB <addr>."""
    global I2C_DEVICE_ADDRESS
    hex_str = sanitize_config_value("i2c_address", value)
    val = parse_value(hex_str) & 0x7F
    if _iic_write_bytes(REG_I2C_ADDRESS, [0xAA, 0xBB, val]):
        I2C_DEVICE_ADDRESS = val
        print(f"[INFO] MCU I2C address changed to 0x{val:02X}")
        return True
    return False


def write_all_hdd_5v(value: Any) -> bool:
    """Set all HDD 5V power switch (0=OFF, 1=ON)."""
    val = sanitize_config_value("all_hdd_5v", value)
    return _iic_write(REG_ALL_HDD_5V, val)


def write_all_hdd_12v(value: Any) -> bool:
    """Set all HDD 12V power switch (0=OFF, 1=ON)."""
    val = sanitize_config_value("all_hdd_12v", value)
    return _iic_write(REG_ALL_HDD, val)


def write_hdd0_12v(value: Any) -> bool:
    """Set HDD0 12V power switch (0=OFF, 1=ON)."""
    val = sanitize_config_value("hdd0_12v", value)
    return _iic_write(REG_HDD0_12V, val)


def write_hdd1_12v(value: Any) -> bool:
    """Set HDD1 12V power switch (0=OFF, 1=ON)."""
    val = sanitize_config_value("hdd1_12v", value)
    return _iic_write(REG_HDD1_12V, val)


def write_hdd2_12v(value: Any) -> bool:
    """Set HDD2 12V power switch (0=OFF, 1=ON)."""
    val = sanitize_config_value("hdd2_12v", value)
    return _iic_write(REG_HDD2_12V, val)


def write_hdd3_12v(value: Any) -> bool:
    """Set HDD3 12V power switch (0=OFF, 1=ON)."""
    val = sanitize_config_value("hdd3_12v", value)
    return _iic_write(REG_HDD3_12V, val)


def write_hdd4_3v3(value: Any) -> bool:
    """Set HDD4 3V3 power switch (0=OFF, 1=ON)."""
    val = sanitize_config_value("hdd4_3v3", value)
    return _iic_write(REG_HDD4_3V3, val)


def write_hdd_on_delay(value: Any) -> bool:
    """Set HDD power-on delay (ms, strictly bounded: 0 ~ 10000)."""
    delay = sanitize_config_value("hdd_on_delay", value)
    arr = [delay & 0xFF, (delay >> 8) & 0xFF]
    return _iic_write_bytes(REG_HDD_ON_DELAY, arr)


def write_hdd_temp_threshold(value: Any, fan_high: Any = None) -> bool:
    """Set HDD temperature threshold (-20 ~ 100°C), capped at fan_high if given."""
    global _last_hdd_temp_set
    temp = parse_value(value)
    if fan_high is not None:
        temp = min(temp, parse_value(fan_high))
    temp = max(-20, min(100, temp))
    _last_hdd_temp_set = temp
    return _iic_write(REG_HDD_TEMP, temp & 0xFF)


def write_fan_mode(value: Any) -> bool:
    """Set fan mode (0=Close, 1=Manual, 2=Auto)."""
    mode = sanitize_config_value("fan_mode", value)
    return _iic_write(REG_FAN_MODE, mode)


def write_fan_frequency(value: Any) -> bool:
    """Set fan frequency (0 ~ 50000 Hz, 32-bit little-endian)."""
    freq = sanitize_config_value("fan_frequency", value)
    arr = [freq & 0xFF, (freq >> 8) & 0xFF, (freq >> 16) & 0xFF, (freq >> 24) & 0xFF]
    return _iic_write_bytes(REG_FAN_FREQUENCY, arr)


def write_fan_duty(value: Any) -> bool:
    """Set fan duty cycle (0 ~ 255)."""
    duty = sanitize_config_value("fan_duty", value)
    return _iic_write(REG_FAN_DUTY, duty)


def write_fan_auto_temp_threshold(temps: List[int]) -> bool:
    """Set 6-node fan temperature thresholds for auto mode (°C)."""
    if not isinstance(temps, (list, tuple)) or len(temps) != 6:
        return False
    clean_temps = [max(0, min(100, int(t))) for t in temps]
    return _iic_write_bytes(REG_FAN_AUTO_TEMP_THRESHOLD, clean_temps)


def write_fan_auto_duty_threshold(duties: List[int]) -> bool:
    """Set 6-node fan duty thresholds for auto mode (0~255)."""
    if not isinstance(duties, (list, tuple)) or len(duties) != 6:
        return False
    clean_duties = [max(0, min(255, int(d))) for d in duties]
    return _iic_write_bytes(REG_FAN_AUTO_DUTY_THRESHOLD, clean_duties)


def write_fan_check(value: Any = 1) -> bool:
    """Trigger fan self-check (0=OFF, 1=ON)."""
    global _last_fan_check_set
    val = sanitize_config_value("fan_check", value)
    _last_fan_check_set = val
    return _iic_write(REG_FAN_CHECK, val)


def write_schmitt_threshold(value: Any) -> bool:
    """Set Schmitt trigger threshold (°C, strictly bounded: 0 ~ 3)."""
    val = sanitize_config_value("schmitt_threshold", value)
    return _iic_write(REG_SCHMITT_THRESHOLD, val)


def write_save_flash(value: Any = 1) -> bool:
    """Trigger MCU to save current settings to internal Flash (0 or 1)."""
    val = sanitize_config_value("save_flash", value)
    res = _iic_write(REG_SAVE_FLASH, val)
    time.sleep(0.15)
    return res


# ==================== Read API Functions ====================

def read_i2c_address() -> Optional[int]:
    """Read MCU I2C address."""
    return _iic_read(REG_I2C_ADDRESS_READ)


def read_all_hdd_5v() -> Optional[int]:
    """Read all HDD 5V power status."""
    return _iic_read(REG_ALL_HDD_5V_READ)


def read_all_hdd_12v() -> Optional[List[int]]:
    """Read all HDD 12V power status list (5 bytes)."""
    return _iic_read_bytes(REG_ALL_HDD_READ, 5)


def read_hdd0_12v() -> Optional[int]:
    """Read HDD0 12V power status."""
    return _iic_read(REG_HDD0_12V_READ)


def read_hdd1_12v() -> Optional[int]:
    """Read HDD1 12V power status."""
    return _iic_read(REG_HDD1_12V_READ)


def read_hdd2_12v() -> Optional[int]:
    """Read HDD2 12V power status."""
    return _iic_read(REG_HDD2_12V_READ)


def read_hdd3_12v() -> Optional[int]:
    """Read HDD3 12V power status."""
    return _iic_read(REG_HDD3_12V_READ)


def read_hdd4_3v3() -> Optional[int]:
    """Read HDD4 3V3 power status."""
    return _iic_read(REG_HDD4_3V3_READ)


def read_hdd_on_delay() -> Optional[int]:
    """Read HDD power-on delay (ms)."""
    data = _iic_read_bytes(REG_HDD_ON_DELAY_READ, 2)
    if data and len(data) == 2:
        return data[0] | (data[1] << 8)
    return None


def read_fan_mode() -> Optional[int]:
    """Read fan mode."""
    return _iic_read(REG_FAN_MODE_READ)


def read_fan_frequency() -> Optional[int]:
    """Read fan PWM frequency (Hz)."""
    data = _iic_read_bytes(REG_FAN_FREQUENCY_READ, 4)
    if data and len(data) == 4:
        return data[0] | (data[1] << 8) | (data[2] << 16) | (data[3] << 24)
    return None


def read_fan_duty() -> Optional[int]:
    """Read fan PWM duty cycle."""
    return _iic_read(REG_FAN_DUTY_READ)


def read_fan_speed() -> Optional[int]:
    """Read fan speed (RPM)."""
    data = _iic_read_bytes(REG_FAN_SPEED_READ, 2)
    if data and len(data) == 2:
        return data[0] | (data[1] << 8)
    return None


def read_fan_auto_temp_threshold() -> Optional[List[int]]:
    """Read 6-node fan temperature thresholds (°C)."""
    data = _iic_read_bytes(REG_FAN_AUTO_TEMP_THRESHOLD_READ, 6)
    if data and len(data) == 6 and not all(b == 0xFF for b in data):
        return list(data)
    return None


def read_fan_auto_duty_threshold() -> Optional[List[int]]:
    """Read 6-node fan duty thresholds (0~255)."""
    data = _iic_read_bytes(REG_FAN_AUTO_DUTY_THRESHOLD_READ, 6)
    if data and len(data) == 6 and not all(b == 0xFF for b in data):
        return list(data)
    return None


def read_schmitt_threshold() -> Optional[int]:
    """Read Schmitt trigger threshold."""
    return _iic_read(REG_SCHMITT_THRESHOLD_READ)


def read_case_temp() -> Optional[int]:
    """Read case temperature (°C)."""
    return _iic_read(REG_CASE_TEMP_READ)


def read_brand() -> Optional[str]:
    """Read brand string from MCU."""
    data = _iic_read_bytes(REG_BRAND_READ, STRING_BRAND_LENGTH)
    if data:
        return bytes(data).decode('ascii', errors='replace').rstrip('\x00')
    return None


def read_version() -> Optional[str]:
    """Read firmware version string from MCU."""
    data = _iic_read_bytes(REG_VERSION_READ, STRING_VERSION_LENGTH)
    if data:
        return bytes(data).decode('ascii', errors='replace').rstrip('\x00')
    return None


def read_voltage_vin() -> Optional[int]:
    """Read VIN input voltage (mV)."""
    data = _iic_read_bytes(REG_VOLTAGE_VIN_READ, 2)
    if data and len(data) == 2:
        return (data[0] << 8) | data[1]
    return None


def read_voltage_12v() -> Optional[int]:
    """Read HDD 12V voltage (mV)."""
    data = _iic_read_bytes(REG_VOLTAGE_12V_READ, 2)
    if data and len(data) == 2:
        return (data[0] << 8) | data[1]
    return None


def read_voltage_5v() -> Optional[int]:
    """Read HDD 5V voltage (mV)."""
    data = _iic_read_bytes(REG_VOLTAGE_5V_READ, 2)
    if data and len(data) == 2:
        return (data[0] << 8) | data[1]
    return None


def read_voltage_pi() -> Optional[int]:
    """Read Raspberry Pi voltage (mV)."""
    data = _iic_read_bytes(REG_VOLTAGE_PI_READ, 2)
    if data and len(data) == 2:
        return (data[0] << 8) | data[1]
    return None


def read_voltage_mcu() -> Optional[int]:
    """Read MCU VREF voltage (mV)."""
    data = _iic_read_bytes(REG_VOLTAGE_MCU_READ, 2)
    if data and len(data) == 2:
        return (data[0] << 8) | data[1]
    return None


def read_voltage_1v25() -> Optional[int]:
    """Read Core 1.25V voltage (mV)."""
    data = _iic_read_bytes(REG_VOLTAGE_1V25_READ, 2)
    if data and len(data) == 2:
        return (data[0] << 8) | data[1]
    return None


def read_all_voltages() -> Dict[str, Optional[int]]:
    """Read all 6 monitored voltages (mV)."""
    return {
        "voltage_vin": read_voltage_vin(),
        "voltage_12v": read_voltage_12v(),
        "voltage_5v": read_voltage_5v(),
        "voltage_pi": read_voltage_pi(),
        "voltage_mcu": read_voltage_mcu(),
        "voltage_1v25": read_voltage_1v25(),
    }


def read_all_data() -> Dict[str, Any]:
    """Read all live sensor and configuration registers from MCU."""
    auto_temps = read_fan_auto_temp_threshold()
    auto_duties = read_fan_auto_duty_threshold()

    return {
        "i2c_address": read_i2c_address(),
        "hdd_5v": read_all_hdd_5v(),
        "hdd_12v_all": read_all_hdd_12v(),
        "hdd0_12v": read_hdd0_12v(),
        "hdd1_12v": read_hdd1_12v(),
        "hdd2_12v": read_hdd2_12v(),
        "hdd3_12v": read_hdd3_12v(),
        "hdd4_3v3": read_hdd4_3v3(),
        "hdd_on_delay": read_hdd_on_delay(),
        "fan_mode": read_fan_mode(),
        "fan_frequency": read_fan_frequency(),
        "fan_duty": read_fan_duty(),
        "fan_speed": read_fan_speed(),
        "fan_auto_temp_threshold": auto_temps,
        "fan_auto_duty_threshold": auto_duties,
        "schmitt_threshold": read_schmitt_threshold(),
        "fan_check": _last_fan_check_set,
        "case_temp": read_case_temp(),
        "brand": read_brand(),
        "version": read_version(),
        "last_hdd_temp_set": _last_hdd_temp_set,
        "voltage_vin": read_voltage_vin(),
        "voltage_12v": read_voltage_12v(),
        "voltage_5v": read_voltage_5v(),
        "voltage_pi": read_voltage_pi(),
        "voltage_mcu": read_voltage_mcu(),
        "voltage_1v25": read_voltage_1v25(),
    }


# ==================== Formatting Helpers ====================

def fmt_power_status(value: Optional[int]) -> str:
    """Format power status (1=ON, 0=OFF)."""
    if value == 1:
        return "ON"
    elif value == 0:
        return "OFF"
    return "ERROR"


def fmt_fan_mode(value: Optional[int]) -> str:
    """Format fan mode number into human-readable description."""
    modes = {0: "0(Close)", 1: "1(Manual)", 2: "2(Auto)", 3: "3(Self-check)"}
    return modes.get(value, "ERROR")


def fmt_value(value: Any, unit: str = "") -> str:
    """Format numerical value with unit, or 'Read failed' if None."""
    if value is not None:
        return f"{value}{unit}"
    return "Read failed"


# ==================== Configuration & Sync Logic ====================

def strip_json_comments(text: str) -> str:
    """Safely strip single-line (//, #) and multi-line (/* */) comments from JSON string."""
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


def load_config(path: str = DEFAULT_CONFIG_PATH) -> Tuple[Optional[Dict[str, Any]], float]:
    """Load configuration from JSON file with comment support and strict boundary validation, returning (config_dict, mtime)."""
    if not os.path.exists(path):
        print(f"[ERROR] Config file not found: {path}")
        return None, 0.0
    try:
        mtime = os.path.getmtime(path)
        with open(path, "r", encoding="utf-8") as f:
            raw = f.read()
        clean = strip_json_comments(raw)
        raw_cfg = json.loads(clean)
        cfg = sanitize_all_config(raw_cfg)
        return cfg, mtime
    except Exception as e:
        print(f"[ERROR] Failed to load config: {e}")
        # Self-healing fallback: construct sanitized default configuration so daemon does not abort
        try:
            default_dict = {k: v.get("default") for k, v in CONFIG_SCHEMA.items() if "default" in v}
            return sanitize_all_config(default_dict), time.time()
        except Exception:
            return None, 0.0


def _replace_config_line_value(line: str, key_to_update: str, new_val: Any) -> str:
    """Safely replace a config line value preserving array syntax [..] and comments."""
    m = re.match(r'^(\s*"([^"]+)"\s*:\s*)(.*)$', line)
    if not m:
        return line
    prefix, key, remainder = m.group(1), m.group(2), m.group(3)
    if key != key_to_update:
        return line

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

    if isinstance(new_val, str):
        val_str = f'"{new_val}"'
    elif isinstance(new_val, bool):
        val_str = "1" if new_val else "0"
    elif isinstance(new_val, list):
        val_str = json.dumps(new_val)
    else:
        val_str = str(new_val)

    comma_str = "," if (has_comma and key_to_update != "save_flash") else ""
    if trailing_comment:
        prefix_val_comma = f"{prefix}{val_str}{comma_str}"
        pad = " " * max(1, 60 - len(prefix_val_comma))
        return f"{prefix_val_comma}{pad}{trailing_comment}\n"
    elif has_comma:
        return f"{prefix}{val_str},\n"
    else:
        return f"{prefix}{val_str}\n"


def update_config_file_preserving_comments(updates: Dict[str, Any], path: str = DEFAULT_CONFIG_PATH) -> bool:
    """Update keys in config JSON file while strictly preserving comments and formatting."""
    if not os.path.exists(path):
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(updates, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"[ERROR] Failed to create config {path}: {e}")
            return False

    try:
        with open(path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        updated_lines = []
        for line in lines:
            line_updated = False
            for k, val in updates.items():
                new_line = _replace_config_line_value(line, k, val)
                if new_line != line:
                    updated_lines.append(new_line)
                    line_updated = True
                    break
            if not line_updated:
                updated_lines.append(line)

        tmp_file = path + ".tmp"
        with open(tmp_file, "w", encoding="utf-8") as f:
            f.writelines(updated_lines)
        os.replace(tmp_file, path)
        return True
    except Exception as e:
        print(f"[ERROR] Failed to update config {path}: {e}")
        return False


def sync_mcu_to_config(config_path: str = DEFAULT_CONFIG_PATH) -> bool:
    """
    Read hardware configuration from MCU and save it into expansion_config.json,
    preserving comments, alignment, and formatting intact.
    Does NOT write any data downward to MCU.
    """
    if not iic_init():
        print("[WARN] Cannot init I2C bus to sync MCU data to config.")
        return False

    mcu_data = read_all_data()
    # Check if read succeeded by verifying at least fan_mode or hdd_5v is not None
    if mcu_data.get("fan_mode") is None and mcu_data.get("hdd_5v") is None:
        print("[WARN] MCU read returned None, skipping config overwrite.")
        return False

    raw_updates: Dict[str, Any] = {}

    addr = mcu_data.get("i2c_address")
    if addr is not None:
        raw_updates["i2c_address"] = f"0x{addr:02X}" if isinstance(addr, int) else str(addr)

    if mcu_data.get("hdd_5v") is not None:
        raw_updates["all_hdd_5v"] = mcu_data["hdd_5v"]

    for k in ("hdd0_12v", "hdd1_12v", "hdd2_12v", "hdd3_12v", "hdd4_3v3"):
        if mcu_data.get(k) is not None:
            raw_updates[k] = mcu_data[k]

    h0 = mcu_data.get("hdd0_12v")
    h1 = mcu_data.get("hdd1_12v")
    h2 = mcu_data.get("hdd2_12v")
    h3 = mcu_data.get("hdd3_12v")
    h4 = mcu_data.get("hdd4_3v3")
    if all(v is not None for v in (h0, h1, h2, h3, h4)):
        raw_updates["all_hdd_12v"] = 1 if (h0 and h1 and h2 and h3 and h4) else 0

    for k in ("hdd_on_delay", "fan_mode", "fan_frequency", "fan_duty",
              "fan_auto_temp_threshold", "fan_auto_duty_threshold",
              "schmitt_threshold"):
        if mcu_data.get(k) is not None:
            raw_updates[k] = mcu_data[k]

    # Validate each field against CONFIG_SCHEMA to ensure corrupted/out-of-range reads are rejected
    updates: Dict[str, Any] = {}
    for k, val in raw_updates.items():
        schema = CONFIG_SCHEMA.get(k)
        if not schema:
            continue
        stype = schema.get("type")
        if stype == "bool":
            if val in (0, 1):
                updates[k] = int(val)
            else:
                print(f"[WARN] sync_mcu_to_config: rejected invalid bool for {k}: {val}")
        elif stype == "int":
            try:
                int_v = int(val)
                min_v = schema.get("min")
                max_v = schema.get("max")
                if min_v is not None and max_v is not None and not (min_v <= int_v <= max_v):
                    print(f"[WARN] sync_mcu_to_config: rejected out-of-range {k}: {val} (allowed {min_v}~{max_v})")
                else:
                    updates[k] = int_v
            except (ValueError, TypeError):
                print(f"[WARN] sync_mcu_to_config: rejected non-integer for {k}: {val}")
        elif stype == "list_int":
            if isinstance(val, (list, tuple)) and len(val) == schema.get("length", 6):
                updates[k] = list(val)
        elif stype == "hex":
            try:
                addr_int = int(val, 0) if isinstance(val, str) else int(val)
                if 0x03 <= addr_int <= 0x77:
                    updates[k] = f"0x{addr_int:02X}"
            except Exception:
                pass

    if not updates:
        return False

    return update_config_file_preserving_comments(updates, config_path)


def save_config(cfg: Dict[str, Any], path: str = DEFAULT_CONFIG_PATH) -> bool:
    """Save configuration dict to JSON file atomically, preserving existing comments if possible."""
    try:
        tmp_path = path + ".tmp"
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            # If only save_flash was reset to 0, preserve all user comments
            if cfg.get("save_flash") == 0:
                content = re.sub(r'("save_flash"\s*:\s*)1', r'\g<1>0', content)
                with open(tmp_path, "w", encoding="utf-8") as f:
                    f.write(content)
                os.replace(tmp_path, path)
                return True

        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=4)
        os.replace(tmp_path, path)
        return True
    except Exception as e:
        print(f"[ERROR] Failed to save config to {path}: {e}")
        return False


def config_content_changed(old_cfg: Optional[Dict[str, Any]], new_cfg: Dict[str, Any]) -> Dict[str, Any]:
    """Detect changed keys between two config dictionaries."""
    changes = {}
    if old_cfg is None:
        return {k: new_cfg[k] for k in new_cfg}
    for key, val in new_cfg.items():
        if key not in old_cfg or old_cfg[key] != val:
            changes[key] = val
    return changes


def apply_changes(cfg: Dict[str, Any], changes: Dict[str, Any],
                  allow_save_flash: bool = True, config_path: str = DEFAULT_CONFIG_PATH) -> bool:
    """
    Apply changed config values to MCU over I2C.
    If save_flash == 1, saves to MCU Flash and automatically resets save_flash to 0.
    """
    if not changes:
        return True

    print("\n[Config Change] Applying detected changes:")
    for key, value in changes.items():
        old_val = cfg.get(key)
        print(f"  {key}: {old_val} -> {value}")

    for key, value in changes.items():
        if key in ("save_flash", "fan_auto_temp_threshold", "fan_auto_duty_threshold",
                   "hdd_temp_auto", "hdd_temp_auto_write", "hdd_temp_threshold"):
            continue

        success = False
        try:
            if key == "i2c_address":
                success = write_i2c_address(value)
            elif key == "all_hdd_5v":
                success = write_all_hdd_5v(value)
            elif key == "all_hdd_12v":
                success = write_all_hdd_12v(value)
            elif key == "hdd0_12v":
                success = write_hdd0_12v(value)
            elif key == "hdd1_12v":
                success = write_hdd1_12v(value)
            elif key == "hdd2_12v":
                success = write_hdd2_12v(value)
            elif key == "hdd3_12v":
                success = write_hdd3_12v(value)
            elif key == "hdd4_3v3":
                success = write_hdd4_3v3(value)
            elif key == "hdd_on_delay":
                success = write_hdd_on_delay(value)
            elif key == "fan_mode":
                success = write_fan_mode(value)
            elif key == "fan_frequency":
                success = write_fan_frequency(value)
            elif key == "fan_duty":
                success = write_fan_duty(value)
            elif key == "fan_check":
                success = write_fan_check(value)
            elif key == "schmitt_threshold":
                success = write_schmitt_threshold(value)
            else:
                continue
        except Exception as e:
            print(f"[ERROR] Apply {key} failed: {e}")
            continue

        status_str = "OK" if success else "FAILED"
        print(f"  [MCU] {key} = {value} -> {status_str}")

    if "fan_auto_temp_threshold" in changes:
        succ = write_fan_auto_temp_threshold(changes["fan_auto_temp_threshold"])
        print(f"  [MCU] fan_auto_temp_threshold = {changes['fan_auto_temp_threshold']} -> {'OK' if succ else 'FAILED'}")

    if "fan_auto_duty_threshold" in changes:
        succ = write_fan_auto_duty_threshold(changes["fan_auto_duty_threshold"])
        print(f"  [MCU] fan_auto_duty_threshold = {changes['fan_auto_duty_threshold']} -> {'OK' if succ else 'FAILED'}")

    # Handle save_flash if requested
    if allow_save_flash and "save_flash" in changes and parse_value(changes["save_flash"]) == 1:
        print("  [MCU] Requesting save to Flash (0xFF)...")
        if write_save_flash(1):
            cfg.update(changes)
            cfg["save_flash"] = 0
            save_config(cfg, config_path)
            print("  [MCU] Save to Flash OK! save_flash automatically reset to 0 in config.")
        else:
            print("  [MCU] Save to Flash FAILED.")

    return True


if __name__ == "__main__":
    print("[api_expansion Test]")
    if iic_init():
        data = read_all_data()
        print("MCU Data Read:")
        for k, v in data.items():
            print(f"  {k}: {v}")
        iic_close()
    else:
        print("I2C initialization failed.")
