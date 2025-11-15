"""
TikTok Automation - Device Controller
ADB wrapper for controlling Android devices
"""

import subprocess
import time
import random
from pathlib import Path
from typing import Tuple, Optional, List
import config
from logger import logger


class DeviceController:
    """Controls Android device via ADB (Android Debug Bridge)"""

    def __init__(self, device_serial: str):
        self.serial = device_serial
        self.adb_path = config.ADB_CONFIG["adb_path"]
        self.is_connected = False
        self._verify_connection()

    # ═══════════════════════════════════════════════════════════════════════════
    # CONNECTION MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════════

    def _verify_connection(self) -> bool:
        """Verify device is connected via ADB"""
        try:
            result = self._run_command("get-state")
            self.is_connected = result.strip() == "device"
            return self.is_connected
        except Exception as e:
            logger.error(f"Failed to verify connection: {e}")
            self.is_connected = False
            return False

    def reconnect(self) -> bool:
        """Attempt to reconnect to device"""
        logger.info(f"Attempting to reconnect to {self.serial}")
        time.sleep(2)
        return self._verify_connection()

    # ═══════════════════════════════════════════════════════════════════════════
    # ADB COMMAND EXECUTION
    # ═══════════════════════════════════════════════════════════════════════════

    def _run_command(self, command: str, timeout: int = None) -> str:
        """Execute ADB command and return output"""
        if timeout is None:
            timeout = config.ADB_CONFIG["command_timeout"]

        # Build full ADB command
        full_command = [self.adb_path, "-s", self.serial] + command.split()

        try:
            result = subprocess.run(
                full_command,
                capture_output=True,
                text=True,
                timeout=timeout,
                check=True
            )
            return result.stdout.strip()
        except subprocess.CalledProcessError as e:
            error_msg = e.stderr.strip() if e.stderr else str(e)
            logger.error(f"ADB command failed: {command} - {error_msg}")
            raise
        except subprocess.TimeoutExpired:
            logger.error(f"ADB command timeout: {command}")
            raise

    def _run_shell_command(self, command: str, timeout: int = None) -> str:
        """Execute shell command on device"""
        return self._run_command(f"shell {command}", timeout=timeout)

    # ═══════════════════════════════════════════════════════════════════════════
    # TOUCH & GESTURE CONTROLS
    # ═══════════════════════════════════════════════════════════════════════════

    def tap(self, x: int, y: int, delay_after: float = None):
        """Tap screen at coordinates"""
        if delay_after is None:
            delay_after = config.UPLOAD_SETTINGS["delay_between_taps"]

        # Add slight randomness for human-like behavior
        if config.UPLOAD_SETTINGS["random_delay_variance"]:
            variance = config.UPLOAD_SETTINGS["random_delay_variance"]
            x += random.randint(-5, 5)
            y += random.randint(-5, 5)

        logger.debug(f"Tap at ({x}, {y})")
        self._run_shell_command(f"input tap {x} {y}")
        time.sleep(delay_after)

    def swipe(self, x1: int, y1: int, x2: int, y2: int,
             duration: int = 300, delay_after: float = 1.0):
        """Swipe from (x1, y1) to (x2, y2)"""
        logger.debug(f"Swipe from ({x1}, {y1}) to ({x2}, {y2})")
        self._run_shell_command(f"input swipe {x1} {y1} {x2} {y2} {duration}")
        time.sleep(delay_after)

    def long_press(self, x: int, y: int, duration: int = 1000,
                   delay_after: float = 1.0):
        """Long press at coordinates"""
        logger.debug(f"Long press at ({x}, {y}) for {duration}ms")
        # Long press is implemented as a swipe with same start and end point
        self._run_shell_command(f"input swipe {x} {y} {x} {y} {duration}")
        time.sleep(delay_after)

    def scroll_down(self, distance: int = 500, delay_after: float = 1.0):
        """Scroll down"""
        # Get screen size
        width, height = self.get_screen_size()
        x = width // 2
        y1 = height * 2 // 3
        y2 = y1 - distance

        self.swipe(x, y1, x, y2, delay_after=delay_after)

    def scroll_up(self, distance: int = 500, delay_after: float = 1.0):
        """Scroll up"""
        width, height = self.get_screen_size()
        x = width // 2
        y1 = height // 3
        y2 = y1 + distance

        self.swipe(x, y1, x, y2, delay_after=delay_after)

    # ═══════════════════════════════════════════════════════════════════════════
    # TEXT INPUT
    # ═══════════════════════════════════════════════════════════════════════════

    def input_text(self, text: str, delay_after: float = 1.0):
        """Input text (use for simple ASCII text)"""
        # Escape special characters
        text = text.replace(" ", "%s")  # Space
        text = text.replace("&", "\\&")
        logger.debug(f"Input text: {text}")
        self._run_shell_command(f"input text '{text}'")
        time.sleep(delay_after)

    def press_key(self, keycode: str, delay_after: float = 0.5):
        """Press a key (KEYCODE_ENTER, KEYCODE_BACK, etc.)"""
        logger.debug(f"Press key: {keycode}")
        self._run_shell_command(f"input keyevent {keycode}")
        time.sleep(delay_after)

    def press_back(self, delay_after: float = 1.0):
        """Press back button"""
        self.press_key("KEYCODE_BACK", delay_after=delay_after)

    def press_home(self, delay_after: float = 1.0):
        """Press home button"""
        self.press_key("KEYCODE_HOME", delay_after=delay_after)

    def press_enter(self, delay_after: float = 0.5):
        """Press enter key"""
        self.press_key("KEYCODE_ENTER", delay_after=delay_after)

    # ═══════════════════════════════════════════════════════════════════════════
    # APP MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════════

    def open_app(self, package_name: str, activity: str = None,
                delay_after: float = 3.0):
        """Open an app by package name"""
        logger.debug(f"Opening app: {package_name}")

        if activity:
            self._run_shell_command(f"am start {package_name}/{activity}")
        else:
            self._run_shell_command(
                f"monkey -p {package_name} -c android.intent.category.LAUNCHER 1"
            )

        time.sleep(delay_after)

    def close_app(self, package_name: str, delay_after: float = 1.0):
        """Force stop an app"""
        logger.debug(f"Closing app: {package_name}")
        self._run_shell_command(f"am force-stop {package_name}")
        time.sleep(delay_after)

    def clear_app_data(self, package_name: str):
        """Clear app data and cache"""
        logger.debug(f"Clearing app data: {package_name}")
        self._run_shell_command(f"pm clear {package_name}")

    def is_app_running(self, package_name: str) -> bool:
        """Check if app is currently running"""
        result = self._run_shell_command("dumpsys window windows | grep -E 'mCurrentFocus'")
        return package_name in result

    # ═══════════════════════════════════════════════════════════════════════════
    # FILE OPERATIONS
    # ═══════════════════════════════════════════════════════════════════════════

    def push_file(self, local_path: str, remote_path: str):
        """Push file from computer to device"""
        logger.debug(f"Pushing file: {local_path} → {remote_path}")
        self._run_command(f"push {local_path} {remote_path}", timeout=120)

    def pull_file(self, remote_path: str, local_path: str):
        """Pull file from device to computer"""
        logger.debug(f"Pulling file: {remote_path} → {local_path}")
        self._run_command(f"pull {remote_path} {local_path}", timeout=120)

    def delete_file(self, remote_path: str):
        """Delete file on device"""
        logger.debug(f"Deleting file: {remote_path}")
        self._run_shell_command(f"rm {remote_path}")

    def file_exists(self, remote_path: str) -> bool:
        """Check if file exists on device"""
        try:
            result = self._run_shell_command(f"test -e {remote_path} && echo 'exists'")
            return "exists" in result
        except:
            return False

    # ═══════════════════════════════════════════════════════════════════════════
    # SCREEN OPERATIONS
    # ═══════════════════════════════════════════════════════════════════════════

    def get_screen_size(self) -> Tuple[int, int]:
        """Get device screen size (width, height)"""
        result = self._run_shell_command("wm size")
        # Parse: "Physical size: 1080x2400"
        size_str = result.split(":")[-1].strip()
        width, height = map(int, size_str.split("x"))
        return width, height

    def take_screenshot(self, save_path: str):
        """Take screenshot and save to computer"""
        logger.debug(f"Taking screenshot: {save_path}")

        # Take screenshot on device
        remote_path = "/sdcard/screenshot.png"
        self._run_shell_command(f"screencap -p {remote_path}")

        # Pull to computer
        self.pull_file(remote_path, save_path)

        # Clean up
        self.delete_file(remote_path)

    def get_screen_state(self) -> str:
        """Check if screen is on or off"""
        result = self._run_shell_command("dumpsys power | grep 'mHoldingDisplay'")
        return "ON" if "true" in result else "OFF"

    def wake_screen(self, delay_after: float = 1.0):
        """Wake up device screen"""
        if self.get_screen_state() == "OFF":
            logger.debug("Waking screen")
            self.press_key("KEYCODE_WAKEUP", delay_after=delay_after)

    def sleep_screen(self, delay_after: float = 1.0):
        """Turn off device screen"""
        if self.get_screen_state() == "ON":
            logger.debug("Sleeping screen")
            self.press_key("KEYCODE_SLEEP", delay_after=delay_after)

    # ═══════════════════════════════════════════════════════════════════════════
    # DEVICE INFO
    # ═══════════════════════════════════════════════════════════════════════════

    def get_device_info(self) -> dict:
        """Get device information"""
        info = {
            "serial": self.serial,
            "manufacturer": self._run_shell_command("getprop ro.product.manufacturer"),
            "model": self._run_shell_command("getprop ro.product.model"),
            "android_version": self._run_shell_command("getprop ro.build.version.release"),
            "sdk_version": self._run_shell_command("getprop ro.build.version.sdk"),
            "screen_size": self.get_screen_size(),
            "battery_level": self.get_battery_level(),
        }
        return info

    def get_battery_level(self) -> int:
        """Get battery level percentage"""
        result = self._run_shell_command("dumpsys battery | grep level")
        # Parse: "level: 85"
        level = int(result.split(":")[-1].strip())
        return level

    # ═══════════════════════════════════════════════════════════════════════════
    # UTILITY METHODS
    # ═══════════════════════════════════════════════════════════════════════════

    def wait(self, seconds: float):
        """Wait for specified seconds (convenience method)"""
        time.sleep(seconds)

    def random_delay(self, min_seconds: float = 0.5, max_seconds: float = 2.0):
        """Wait for random duration (human-like behavior)"""
        delay = random.uniform(min_seconds, max_seconds)
        time.sleep(delay)

    # ═══════════════════════════════════════════════════════════════════════════
    # TIKTOK-SPECIFIC HELPERS
    # ═══════════════════════════════════════════════════════════════════════════

    def open_tiktok(self):
        """Open TikTok app"""
        self.open_app("com.zhiliaoapp.musically", delay_after=5.0)

    def close_tiktok(self):
        """Close TikTok app"""
        self.close_app("com.zhiliaoapp.musically")

    def is_tiktok_running(self) -> bool:
        """Check if TikTok is running"""
        return self.is_app_running("com.zhiliaoapp.musically")


# ═══════════════════════════════════════════════════════════════════════════════
# DEVICE MANAGER - Manage Multiple Devices
# ═══════════════════════════════════════════════════════════════════════════════

class DeviceManager:
    """Manage multiple Android devices"""

    def __init__(self):
        self.devices = {}
        self._initialize_devices()

    def _initialize_devices(self):
        """Initialize all configured devices"""
        for device_id, device_config in config.DEVICES.items():
            try:
                serial = device_config["serial"]
                controller = DeviceController(serial)

                if controller.is_connected:
                    self.devices[device_id] = controller
                    logger.info(f"Device connected: {device_id} ({serial})")
                else:
                    logger.warning(f"Device not found: {device_id} ({serial})")

            except Exception as e:
                logger.error(f"Failed to initialize {device_id}: {e}")

    def get_device(self, device_id: str) -> Optional[DeviceController]:
        """Get device controller by ID"""
        return self.devices.get(device_id)

    def get_connected_devices(self) -> List[str]:
        """Get list of connected device IDs"""
        return list(self.devices.keys())

    def get_device_count(self) -> int:
        """Get number of connected devices"""
        return len(self.devices)

    @staticmethod
    def list_all_devices() -> List[str]:
        """List all devices connected via ADB"""
        try:
            result = subprocess.run(
                [config.ADB_CONFIG["adb_path"], "devices"],
                capture_output=True,
                text=True,
                check=True
            )

            # Parse output
            devices = []
            for line in result.stdout.split("\n")[1:]:  # Skip header
                if "\tdevice" in line:
                    serial = line.split("\t")[0]
                    devices.append(serial)

            return devices

        except Exception as e:
            logger.error(f"Failed to list devices: {e}")
            return []


# ═══════════════════════════════════════════════════════════════════════════════
# USAGE EXAMPLE
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("🔍 Listing all connected devices...\n")

    # List all connected devices
    devices = DeviceManager.list_all_devices()
    if devices:
        print(f"Found {len(devices)} device(s):")
        for serial in devices:
            print(f"  - {serial}")
    else:
        print("No devices found. Make sure:")
        print("  1. USB debugging is enabled on your device")
        print("  2. Device is connected via USB")
        print("  3. ADB is installed and in your PATH")
        exit(1)

    # Test device controller
    print(f"\n🧪 Testing device controller with: {devices[0]}\n")

    device = DeviceController(devices[0])
    if device.is_connected:
        info = device.get_device_info()
        print("Device Info:")
        for key, value in info.items():
            print(f"  {key}: {value}")

        print("\n✅ Device controller test completed!")
    else:
        print("❌ Failed to connect to device")
