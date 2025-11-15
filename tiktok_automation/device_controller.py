"""
Device Controller - ADB Wrapper
Controls Android devices via USB using Android Debug Bridge
"""

import subprocess
import time
import random
from pathlib import Path
from typing import Optional, Tuple, List
import config
from logger import logger


class DeviceController:
    """Control Android device via ADB"""

    def __init__(self, device_serial: str):
        """Initialize device controller"""
        self.device_serial = device_serial
        self.connected = False
        self.check_connection()

    def _run_adb_command(self, command: List[str], timeout: int = 30) -> Tuple[bool, str]:
        """
        Execute ADB command
        Returns: (success: bool, output: str)
        """
        full_command = ['adb', '-s', self.device_serial] + command

        try:
            result = subprocess.run(
                full_command,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            success = result.returncode == 0
            output = result.stdout.strip() if success else result.stderr.strip()
            return success, output
        except subprocess.TimeoutExpired:
            logger.error(f"ADB command timeout: {' '.join(command)}")
            return False, "Command timeout"
        except Exception as e:
            logger.error(f"ADB command error: {e}")
            return False, str(e)

    # ════════════════════════════════════════════════════════════════════════════
    # CONNECTION MANAGEMENT
    # ════════════════════════════════════════════════════════════════════════════

    def check_connection(self) -> bool:
        """Check if device is connected"""
        success, output = self._run_adb_command(['get-state'])
        self.connected = success and output == 'device'
        return self.connected

    def wait_for_device(self, timeout: int = 30) -> bool:
        """Wait for device to be ready"""
        success, _ = self._run_adb_command(['wait-for-device'], timeout=timeout)
        if success:
            self.connected = True
        return success

    def reconnect(self) -> bool:
        """Reconnect to device"""
        logger.info(f"Reconnecting to device: {self.device_serial}")
        self._run_adb_command(['kill-server'])
        time.sleep(2)
        self._run_adb_command(['start-server'])
        time.sleep(2)
        return self.check_connection()

    # ════════════════════════════════════════════════════════════════════════════
    # SCREEN CONTROL
    # ════════════════════════════════════════════════════════════════════════════

    def tap(self, x: int, y: int, delay: int = None):
        """Tap at coordinates (x, y)"""
        if delay is None:
            delay = config.TIMINGS['tap_delay']

        # Add random variance if enabled
        if config.UPLOAD_CONFIG['randomize_timing']:
            variance = config.UPLOAD_CONFIG['timing_variance']
            x += random.randint(-10, 10)
            y += random.randint(-10, 10)
            delay = int(delay * (1 + random.uniform(-variance, variance)))

        self._run_adb_command(['shell', 'input', 'tap', str(x), str(y)])
        time.sleep(delay / 1000)  # Convert ms to seconds

    def swipe(self, x1: int, y1: int, x2: int, y2: int, duration: int = 300):
        """Swipe from (x1, y1) to (x2, y2)"""
        self._run_adb_command([
            'shell', 'input', 'swipe',
            str(x1), str(y1), str(x2), str(y2), str(duration)
        ])
        time.sleep((duration + 500) / 1000)

    def input_text(self, text: str, delay: int = 100):
        """Input text (use for captions, hashtags)"""
        # Escape special characters
        text = text.replace(' ', '%s').replace('&', '\\&')

        self._run_adb_command(['shell', 'input', 'text', text])
        time.sleep(delay / 1000)

    def press_back(self):
        """Press back button"""
        self._run_adb_command(['shell', 'input', 'keyevent', 'KEYCODE_BACK'])
        time.sleep(config.TIMINGS['tap_delay'] / 1000)

    def press_home(self):
        """Press home button"""
        self._run_adb_command(['shell', 'input', 'keyevent', 'KEYCODE_HOME'])
        time.sleep(config.TIMINGS['tap_delay'] / 1000)

    def press_enter(self):
        """Press enter key"""
        self._run_adb_command(['shell', 'input', 'keyevent', 'KEYCODE_ENTER'])
        time.sleep(config.TIMINGS['tap_delay'] / 1000)

    # ════════════════════════════════════════════════════════════════════════════
    # APP CONTROL
    # ════════════════════════════════════════════════════════════════════════════

    def launch_tiktok(self) -> bool:
        """Launch TikTok app"""
        logger.info(f"Launching TikTok on {self.device_serial}")

        package = config.TIKTOK_CONFIG['package_name']
        activity = config.TIKTOK_CONFIG['activity_name']

        success, output = self._run_adb_command([
            'shell', 'am', 'start', '-n', f"{package}/{package}{activity}"
        ])

        if success:
            time.sleep(config.TIMINGS['app_launch'] / 1000)
            return True
        else:
            logger.error(f"Failed to launch TikTok: {output}")
            return False

    def close_tiktok(self):
        """Close TikTok app"""
        package = config.TIKTOK_CONFIG['package_name']
        self._run_adb_command(['shell', 'am', 'force-stop', package])
        time.sleep(1)

    def is_app_running(self, package_name: str = None) -> bool:
        """Check if app is running"""
        if package_name is None:
            package_name = config.TIKTOK_CONFIG['package_name']

        success, output = self._run_adb_command([
            'shell', 'pidof', package_name
        ])

        return success and output != ""

    def clear_app_data(self, package_name: str = None):
        """Clear app data and cache"""
        if package_name is None:
            package_name = config.TIKTOK_CONFIG['package_name']

        logger.warning(f"Clearing app data for {package_name}")
        self._run_adb_command(['shell', 'pm', 'clear', package_name])
        time.sleep(2)

    # ════════════════════════════════════════════════════════════════════════════
    # FILE MANAGEMENT
    # ════════════════════════════════════════════════════════════════════════════

    def push_file(self, local_path: str, remote_path: str) -> bool:
        """Push file to device"""
        logger.debug(f"Pushing file: {local_path} -> {remote_path}")

        success, output = self._run_adb_command([
            'push', local_path, remote_path
        ], timeout=120)

        if not success:
            logger.error(f"Failed to push file: {output}")

        return success

    def pull_file(self, remote_path: str, local_path: str) -> bool:
        """Pull file from device"""
        success, output = self._run_adb_command([
            'pull', remote_path, local_path
        ], timeout=120)

        if not success:
            logger.error(f"Failed to pull file: {output}")

        return success

    def delete_file(self, remote_path: str):
        """Delete file on device"""
        self._run_adb_command(['shell', 'rm', '-f', remote_path])

    def list_files(self, remote_path: str) -> List[str]:
        """List files in directory on device"""
        success, output = self._run_adb_command(['shell', 'ls', remote_path])

        if success:
            return output.split('\n')
        return []

    # ════════════════════════════════════════════════════════════════════════════
    # SCREEN CAPTURE
    # ════════════════════════════════════════════════════════════════════════════

    def screenshot(self, save_path: str) -> bool:
        """Take screenshot and save to local file"""
        remote_path = '/sdcard/screenshot.png'

        # Take screenshot
        success, _ = self._run_adb_command([
            'shell', 'screencap', '-p', remote_path
        ])

        if success:
            # Pull screenshot
            success = self.pull_file(remote_path, save_path)
            # Delete from device
            self.delete_file(remote_path)

        return success

    def screen_record(self, duration: int, save_path: str) -> bool:
        """Record screen for specified duration"""
        remote_path = '/sdcard/screenrecord.mp4'

        # Start recording (runs in background)
        self._run_adb_command([
            'shell', 'screenrecord', '--time-limit', str(duration), remote_path
        ])

        # Wait for recording to finish
        time.sleep(duration + 2)

        # Pull recording
        success = self.pull_file(remote_path, save_path)

        # Delete from device
        self.delete_file(remote_path)

        return success

    # ════════════════════════════════════════════════════════════════════════════
    # DEVICE INFO
    # ════════════════════════════════════════════════════════════════════════════

    def get_screen_size(self) -> Tuple[int, int]:
        """Get screen resolution"""
        success, output = self._run_adb_command([
            'shell', 'wm', 'size'
        ])

        if success:
            # Output: "Physical size: 1080x2340"
            size_str = output.split(':')[-1].strip()
            width, height = map(int, size_str.split('x'))
            return width, height

        return 1080, 2340  # Default Samsung A15 resolution

    def get_battery_level(self) -> int:
        """Get battery level percentage"""
        success, output = self._run_adb_command([
            'shell', 'dumpsys', 'battery'
        ])

        if success:
            for line in output.split('\n'):
                if 'level:' in line:
                    return int(line.split(':')[1].strip())

        return 0

    def get_device_model(self) -> str:
        """Get device model"""
        success, output = self._run_adb_command([
            'shell', 'getprop', 'ro.product.model'
        ])

        return output if success else "Unknown"

    def get_android_version(self) -> str:
        """Get Android version"""
        success, output = self._run_adb_command([
            'shell', 'getprop', 'ro.build.version.release'
        ])

        return output if success else "Unknown"

    # ════════════════════════════════════════════════════════════════════════════
    # UTILITY FUNCTIONS
    # ════════════════════════════════════════════════════════════════════════════

    def wake_screen(self):
        """Wake up screen"""
        self._run_adb_command(['shell', 'input', 'keyevent', 'KEYCODE_WAKEUP'])
        time.sleep(0.5)

    def unlock_screen(self, pattern: str = None):
        """Unlock screen (swipe up or pattern)"""
        # Get screen size
        width, height = self.get_screen_size()

        # Swipe up to unlock
        self.swipe(
            width // 2, height - 200,
            width // 2, height // 2,
            duration=300
        )

        # If pattern unlock is needed
        if pattern:
            # Pattern unlock logic here
            pass

    def enable_wifi(self):
        """Enable WiFi"""
        self._run_adb_command(['shell', 'svc', 'wifi', 'enable'])

    def disable_wifi(self):
        """Disable WiFi"""
        self._run_adb_command(['shell', 'svc', 'wifi', 'disable'])

    def enable_mobile_data(self):
        """Enable mobile data"""
        self._run_adb_command(['shell', 'svc', 'data', 'enable'])

    def disable_mobile_data(self):
        """Disable mobile data"""
        self._run_adb_command(['shell', 'svc', 'data', 'disable'])

    def get_device_status(self) -> dict:
        """Get comprehensive device status"""
        return {
            'connected': self.check_connection(),
            'serial': self.device_serial,
            'model': self.get_device_model(),
            'android_version': self.get_android_version(),
            'screen_size': self.get_screen_size(),
            'battery_level': self.get_battery_level(),
            'tiktok_running': self.is_app_running(),
        }


def list_connected_devices() -> List[str]:
    """List all connected ADB devices"""
    try:
        result = subprocess.run(
            ['adb', 'devices'],
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')[1:]  # Skip header
            devices = []
            for line in lines:
                if line.strip() and '\tdevice' in line:
                    serial = line.split('\t')[0]
                    devices.append(serial)
            return devices
        return []
    except Exception as e:
        logger.error(f"Error listing devices: {e}")
        return []


if __name__ == "__main__":
    # Test device controller
    print("Scanning for connected devices...")
    devices = list_connected_devices()

    if devices:
        print(f"Found {len(devices)} device(s):")
        for device_serial in devices:
            print(f"\nTesting device: {device_serial}")
            controller = DeviceController(device_serial)
            status = controller.get_device_status()

            print(f"  Model: {status['model']}")
            print(f"  Android: {status['android_version']}")
            print(f"  Screen: {status['screen_size']}")
            print(f"  Battery: {status['battery_level']}%")
            print(f"  TikTok Running: {status['tiktok_running']}")
    else:
        print("No devices found. Make sure:")
        print("  1. USB debugging is enabled")
        print("  2. Device is connected via USB")
        print("  3. ADB drivers are installed")
