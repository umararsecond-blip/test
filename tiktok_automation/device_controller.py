"""
TikTok Automation System - Device Controller
============================================

This module provides a wrapper around ADB (Android Debug Bridge) commands
to control Android devices connected via USB.

All device interactions go through this class for consistency and error handling.
"""

import subprocess
import time
import random
import os
from typing import Tuple, Optional, List
from config import ADB_COMMAND_TIMEOUT, SWIPE_DURATION


class DeviceController:
    """
    Wrapper class for ADB commands to control Android devices.

    This class provides high-level methods for common device operations like
    tapping, swiping, typing text, and file transfers.
    """

    def __init__(self, device_id: str, device_name: str = "Unknown"):
        """
        Initialize the device controller.

        Args:
            device_id: ADB device ID (from 'adb devices' command)
            device_name: Human-readable device name (for logging)
        """
        self.device_id = device_id
        self.device_name = device_name
        self.timeout = ADB_COMMAND_TIMEOUT

    def _run_adb_command(self, command: List[str], timeout: Optional[int] = None) -> Tuple[bool, str]:
        """
        Execute an ADB command and return the result.

        Args:
            command: List of command arguments (e.g., ['shell', 'input', 'tap', '100', '200'])
            timeout: Command timeout in seconds (uses default if not specified)

        Returns:
            Tuple of (success: bool, output: str)
        """
        if timeout is None:
            timeout = self.timeout

        # Build full ADB command
        full_command = ['adb', '-s', self.device_id] + command

        try:
            result = subprocess.run(
                full_command,
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False
            )

            # Check if command was successful
            if result.returncode == 0:
                return True, result.stdout.strip()
            else:
                return False, result.stderr.strip()

        except subprocess.TimeoutExpired:
            return False, f"Command timed out after {timeout} seconds"
        except FileNotFoundError:
            return False, "ADB not found. Please ensure ADB is installed and in PATH"
        except Exception as e:
            return False, f"Error executing ADB command: {str(e)}"

    def tap(self, x: int, y: int, delay_after: float = 0) -> bool:
        """
        Tap at specific screen coordinates.

        Args:
            x: Horizontal position (pixels from left)
            y: Vertical position (pixels from top)
            delay_after: Optional delay after tap (seconds)

        Returns:
            True if successful, False otherwise
        """
        success, output = self._run_adb_command(['shell', 'input', 'tap', str(x), str(y)])

        if success and delay_after > 0:
            time.sleep(delay_after)

        return success

    def swipe(self, x1: int, y1: int, x2: int, y2: int, duration: Optional[int] = None) -> bool:
        """
        Swipe from one point to another.

        Args:
            x1: Start X coordinate
            y1: Start Y coordinate
            x2: End X coordinate
            y2: End Y coordinate
            duration: Swipe duration in milliseconds (uses default if not specified)

        Returns:
            True if successful, False otherwise
        """
        if duration is None:
            duration = SWIPE_DURATION

        success, output = self._run_adb_command([
            'shell', 'input', 'swipe',
            str(x1), str(y1), str(x2), str(y2), str(duration)
        ])

        return success

    def type_text(self, text: str, delay_after: float = 0) -> bool:
        """
        Type text using the on-screen keyboard.

        Note: This method handles special characters and spaces.
        Spaces are replaced with %s, and special characters are escaped.

        Args:
            text: Text to type
            delay_after: Optional delay after typing (seconds)

        Returns:
            True if successful, False otherwise
        """
        # Replace spaces with %s (ADB input text format)
        text_escaped = text.replace(' ', '%s')

        # Escape special characters
        special_chars = ['&', '(', ')', '<', '>', '|', ';', '\\', '"', "'", '`']
        for char in special_chars:
            text_escaped = text_escaped.replace(char, f'\\{char}')

        success, output = self._run_adb_command(['shell', 'input', 'text', text_escaped])

        if success and delay_after > 0:
            time.sleep(delay_after)

        return success

    def press_key(self, keycode: str) -> bool:
        """
        Press a hardware or software key.

        Common keycodes:
        - KEYCODE_HOME: Home button
        - KEYCODE_BACK: Back button
        - KEYCODE_MENU: Menu button
        - KEYCODE_ENTER: Enter key
        - KEYCODE_DEL: Delete/Backspace

        Args:
            keycode: Android keycode name

        Returns:
            True if successful, False otherwise
        """
        success, output = self._run_adb_command(['shell', 'input', 'keyevent', keycode])
        return success

    def press_home(self) -> bool:
        """Press the home button."""
        return self.press_key('KEYCODE_HOME')

    def press_back(self) -> bool:
        """Press the back button."""
        return self.press_key('KEYCODE_BACK')

    def press_enter(self) -> bool:
        """Press the enter key."""
        return self.press_key('KEYCODE_ENTER')

    def push_file(self, local_path: str, remote_path: str) -> bool:
        """
        Transfer a file from computer to device.

        Args:
            local_path: Path to file on computer
            remote_path: Destination path on device

        Returns:
            True if successful, False otherwise
        """
        # Create remote directory if it doesn't exist
        remote_dir = os.path.dirname(remote_path)
        self._run_adb_command(['shell', 'mkdir', '-p', remote_dir])

        # Transfer file
        success, output = self._run_adb_command(['push', local_path, remote_path], timeout=120)
        return success

    def pull_file(self, remote_path: str, local_path: str) -> bool:
        """
        Download a file from device to computer.

        Args:
            remote_path: Path to file on device
            local_path: Destination path on computer

        Returns:
            True if successful, False otherwise
        """
        # Create local directory if it doesn't exist
        local_dir = os.path.dirname(local_path)
        if local_dir:
            os.makedirs(local_dir, exist_ok=True)

        # Transfer file
        success, output = self._run_adb_command(['pull', remote_path, local_path], timeout=120)
        return success

    def start_app(self, package_name: str) -> bool:
        """
        Launch an app by its package name.

        Args:
            package_name: Android app package name (e.g., 'com.zhiliaoapp.musically')

        Returns:
            True if successful, False otherwise
        """
        success, output = self._run_adb_command([
            'shell', 'monkey', '-p', package_name, '-c',
            'android.intent.category.LAUNCHER', '1'
        ])
        return success

    def stop_app(self, package_name: str) -> bool:
        """
        Force stop an app.

        Args:
            package_name: Android app package name

        Returns:
            True if successful, False otherwise
        """
        success, output = self._run_adb_command(['shell', 'am', 'force-stop', package_name])
        return success

    def get_screen_size(self) -> Optional[Tuple[int, int]]:
        """
        Get device screen resolution.

        Returns:
            Tuple of (width, height) in pixels, or None if failed
        """
        success, output = self._run_adb_command(['shell', 'wm', 'size'])

        if success and 'Physical size:' in output:
            try:
                # Parse output like "Physical size: 1080x2340"
                size_str = output.split('Physical size:')[1].strip()
                width, height = map(int, size_str.split('x'))
                return (width, height)
            except:
                pass

        return None

    def take_screenshot(self, save_path: str) -> bool:
        """
        Capture device screenshot and save to computer.

        Args:
            save_path: Where to save screenshot on computer

        Returns:
            True if successful, False otherwise
        """
        # Take screenshot on device
        remote_path = '/sdcard/screenshot_temp.png'
        success, output = self._run_adb_command(['shell', 'screencap', '-p', remote_path])

        if not success:
            return False

        # Pull screenshot to computer
        success = self.pull_file(remote_path, save_path)

        # Delete temporary file on device
        self._run_adb_command(['shell', 'rm', remote_path])

        return success

    def is_screen_on(self) -> bool:
        """
        Check if device screen is on.

        Returns:
            True if screen is on, False otherwise
        """
        success, output = self._run_adb_command(['shell', 'dumpsys', 'power'])

        if success:
            # Look for "Display Power: state=" in output
            for line in output.split('\n'):
                if 'mHoldingDisplaySuspendBlocker=' in line:
                    return 'true' in line.lower()
                if 'Display Power: state=' in line:
                    return 'ON' in line or 'DOZE' in line

        return False

    def wake_screen(self) -> bool:
        """
        Wake up device screen if it's off.

        Returns:
            True if successful, False otherwise
        """
        if not self.is_screen_on():
            return self.press_key('KEYCODE_WAKEUP')
        return True

    def unlock_screen(self, swipe_up: bool = True) -> bool:
        """
        Unlock device screen.

        This performs a basic swipe-up unlock. For devices with PIN/pattern/password,
        you'll need to customize this method.

        Args:
            swipe_up: Whether to perform swipe-up gesture (common unlock method)

        Returns:
            True if successful, False otherwise
        """
        # First, wake the screen
        if not self.wake_screen():
            return False

        time.sleep(1)

        # Perform swipe up to unlock (works for basic swipe unlock)
        if swipe_up:
            # Get screen size to calculate swipe coordinates
            screen_size = self.get_screen_size()
            if screen_size:
                width, height = screen_size
                # Swipe from bottom center to top center
                return self.swipe(
                    width // 2, int(height * 0.8),
                    width // 2, int(height * 0.2),
                    duration=500
                )

        return True

    def get_current_app(self) -> Optional[str]:
        """
        Get the package name of the currently focused app.

        Returns:
            Package name string, or None if failed
        """
        success, output = self._run_adb_command(['shell', 'dumpsys', 'window', 'windows'])

        if success:
            for line in output.split('\n'):
                if 'mCurrentFocus' in line or 'mFocusedApp' in line:
                    # Extract package name from line
                    try:
                        parts = line.split('/')
                        if len(parts) > 0:
                            package = parts[0].split()[-1]
                            return package
                    except:
                        pass

        return None

    def is_app_running(self, package_name: str) -> bool:
        """
        Check if an app is currently running.

        Args:
            package_name: Android app package name

        Returns:
            True if app is running, False otherwise
        """
        success, output = self._run_adb_command(['shell', 'ps'])

        if success:
            return package_name in output

        return False

    def clear_app_data(self, package_name: str) -> bool:
        """
        Clear app data and cache.

        WARNING: This will log out the user and delete all app data!
        Use with caution.

        Args:
            package_name: Android app package name

        Returns:
            True if successful, False otherwise
        """
        success, output = self._run_adb_command(['shell', 'pm', 'clear', package_name])
        return success

    def get_device_info(self) -> dict:
        """
        Get device information (model, Android version, etc.).

        Returns:
            Dictionary with device information
        """
        info = {
            'device_id': self.device_id,
            'device_name': self.device_name,
            'model': 'Unknown',
            'android_version': 'Unknown',
            'screen_size': None
        }

        # Get model
        success, output = self._run_adb_command(['shell', 'getprop', 'ro.product.model'])
        if success:
            info['model'] = output

        # Get Android version
        success, output = self._run_adb_command(['shell', 'getprop', 'ro.build.version.release'])
        if success:
            info['android_version'] = output

        # Get screen size
        info['screen_size'] = self.get_screen_size()

        return info

    def wait_for_idle(self, timeout: int = 10) -> bool:
        """
        Wait for device to be idle (no animations or loading).

        This is useful to wait for UI transitions to complete.

        Args:
            timeout: Maximum time to wait in seconds

        Returns:
            True if device became idle, False if timeout
        """
        success, output = self._run_adb_command(['shell', 'am', 'wait-for-idle'], timeout=timeout)
        return success

    def get_battery_level(self) -> Optional[int]:
        """
        Get device battery level.

        Returns:
            Battery level as integer (0-100), or None if failed
        """
        success, output = self._run_adb_command(['shell', 'dumpsys', 'battery'])

        if success:
            for line in output.split('\n'):
                if 'level:' in line:
                    try:
                        level = int(line.split(':')[1].strip())
                        return level
                    except:
                        pass

        return None

    def is_connected(self) -> bool:
        """
        Check if device is connected and responsive.

        Returns:
            True if connected, False otherwise
        """
        success, output = self._run_adb_command(['get-state'], timeout=5)
        return success and 'device' in output.lower()

    def reboot(self) -> bool:
        """
        Reboot the device.

        WARNING: This will restart the device!

        Returns:
            True if reboot command sent successfully
        """
        success, output = self._run_adb_command(['reboot'])
        return success

    def get_clipboard(self) -> Optional[str]:
        """
        Get text from device clipboard.

        Returns:
            Clipboard text, or None if failed
        """
        success, output = self._run_adb_command(['shell', 'am', 'broadcast', '-a', 'clipper.get'])
        if success:
            return output
        return None

    def set_clipboard(self, text: str) -> bool:
        """
        Set device clipboard text.

        Args:
            text: Text to copy to clipboard

        Returns:
            True if successful, False otherwise
        """
        success, output = self._run_adb_command(['shell', 'am', 'broadcast', '-a', 'clipper.set', '-e', 'text', text])
        return success


def get_connected_devices() -> List[Tuple[str, str]]:
    """
    Get list of all connected Android devices.

    Returns:
        List of tuples (device_id, device_status)
    """
    try:
        result = subprocess.run(
            ['adb', 'devices'],
            capture_output=True,
            text=True,
            timeout=10,
            check=False
        )

        if result.returncode != 0:
            return []

        devices = []
        lines = result.stdout.strip().split('\n')[1:]  # Skip header line

        for line in lines:
            if line.strip():
                parts = line.split()
                if len(parts) >= 2:
                    device_id = parts[0]
                    status = parts[1]
                    devices.append((device_id, status))

        return devices

    except Exception:
        return []


def is_adb_installed() -> bool:
    """
    Check if ADB is installed and available in PATH.

    Returns:
        True if ADB is available, False otherwise
    """
    try:
        result = subprocess.run(
            ['adb', 'version'],
            capture_output=True,
            text=True,
            timeout=5,
            check=False
        )
        return result.returncode == 0
    except FileNotFoundError:
        return False
    except Exception:
        return False
