"""
TikTok Automation System - Setup Checker
========================================

This script checks if your system is ready to run TikTok automation.

It verifies:
- ADB installation
- Python dependencies
- Device connections
- TikTok app accessibility
- Device configurations

Usage:
    python test_setup.py
"""

import sys
import os
import subprocess
from typing import List, Tuple, Dict

from device_controller import DeviceController, get_connected_devices, is_adb_installed
from logger import quick_log_info, quick_log_error, quick_log_success, quick_log_warning
from config import DEVICES, TIKTOK_PACKAGE, VIDEOS_FOLDER, LOGS_DIR, UPLOAD_QUEUE_CSV


class SetupChecker:
    """
    Comprehensive system setup checker.
    """

    def __init__(self):
        """Initialize setup checker."""
        self.checks_passed = 0
        self.checks_failed = 0
        self.warnings = 0

    def print_header(self, title: str):
        """Print section header."""
        print("\n" + "=" * 70)
        print(title)
        print("=" * 70 + "\n")

    def check_adb_installation(self) -> bool:
        """Check if ADB is installed and accessible."""
        self.print_header("Checking ADB Installation")

        if not is_adb_installed():
            quick_log_error("ADB is NOT installed or not in PATH")
            quick_log_error("Please install Android SDK Platform Tools")
            quick_log_error("Download: https://developer.android.com/studio/releases/platform-tools")
            self.checks_failed += 1
            return False

        # Get ADB version
        try:
            result = subprocess.run(
                ['adb', 'version'],
                capture_output=True,
                text=True,
                timeout=5,
                check=False
            )

            version_output = result.stdout.strip()
            quick_log_success("ADB is installed")
            quick_log_info(f"Version: {version_output.split()[4] if len(version_output.split()) > 4 else 'Unknown'}")
            self.checks_passed += 1
            return True

        except Exception as e:
            quick_log_error(f"Error checking ADB version: {str(e)}")
            self.checks_failed += 1
            return False

    def check_python_dependencies(self) -> bool:
        """Check if required Python packages are installed."""
        self.print_header("Checking Python Dependencies")

        required_packages = ['pandas']
        all_installed = True

        for package in required_packages:
            try:
                __import__(package)
                quick_log_success(f"{package} is installed")
                self.checks_passed += 1
            except ImportError:
                quick_log_error(f"{package} is NOT installed")
                quick_log_error(f"Install with: pip install {package}")
                self.checks_failed += 1
                all_installed = False

        return all_installed

    def check_device_connections(self) -> List[Tuple[str, str]]:
        """Check connected devices."""
        self.print_header("Checking Device Connections")

        devices = get_connected_devices()

        if not devices:
            quick_log_error("No devices connected via USB")
            quick_log_error("Please:")
            quick_log_error("  1. Connect Android device via USB")
            quick_log_error("  2. Enable USB debugging in Developer Options")
            quick_log_error("  3. Accept USB debugging prompt on device")
            self.checks_failed += 1
            return []

        quick_log_success(f"Found {len(devices)} connected device(s)")

        for device_id, status in devices:
            if status == 'device':
                quick_log_success(f"  {device_id} - Ready")
                self.checks_passed += 1
            elif status == 'unauthorized':
                quick_log_error(f"  {device_id} - UNAUTHORIZED (accept USB debugging prompt)")
                self.checks_failed += 1
            else:
                quick_log_warning(f"  {device_id} - {status}")
                self.warnings += 1

        return devices

    def check_device_details(self, device_id: str, device_name: str):
        """Check and display device details."""
        print(f"\nTesting Device: {device_name}")
        print("-" * 70)

        controller = DeviceController(device_id, device_name)

        # Check connection
        if not controller.is_connected():
            quick_log_error(f"  Cannot connect to {device_name}")
            self.checks_failed += 1
            return

        # Get device info
        info = controller.get_device_info()

        quick_log_info(f"  Model: {info['model']}")
        quick_log_info(f"  Android Version: {info['android_version']}")

        # Check screen size
        screen_size = info['screen_size']
        if screen_size:
            width, height = screen_size
            quick_log_info(f"  Screen Size: {width}x{height}")
            self.checks_passed += 1
        else:
            quick_log_warning("  Could not detect screen size")
            self.warnings += 1

        # Check battery
        battery = controller.get_battery_level()
        if battery is not None:
            quick_log_info(f"  Battery Level: {battery}%")
            if battery < 20:
                quick_log_warning("  Battery is low - consider charging")
                self.warnings += 1
        else:
            quick_log_warning("  Could not detect battery level")

        # Test basic operations
        quick_log_info("  Testing basic operations...")

        # Test tap
        screen_size = controller.get_screen_size()
        if screen_size:
            width, height = screen_size
            center_x, center_y = width // 2, height // 2

            if controller.tap(center_x, center_y):
                quick_log_success("  - Tap command works")
                self.checks_passed += 1
            else:
                quick_log_error("  - Tap command failed")
                self.checks_failed += 1

    def check_tiktok_app(self, device_id: str, device_name: str):
        """Check if TikTok app is installed and accessible."""
        print(f"\nChecking TikTok App: {device_name}")
        print("-" * 70)

        controller = DeviceController(device_id, device_name)

        # Check if app is installed
        success, output = controller._run_adb_command(['shell', 'pm', 'list', 'packages', TIKTOK_PACKAGE])

        if success and TIKTOK_PACKAGE in output:
            quick_log_success(f"  TikTok app is installed ({TIKTOK_PACKAGE})")
            self.checks_passed += 1

            # Try to launch app
            quick_log_info("  Attempting to launch TikTok...")
            if controller.start_app(TIKTOK_PACKAGE):
                quick_log_success("  TikTok app launched successfully")
                self.checks_passed += 1

                # Return to home
                import time
                time.sleep(2)
                controller.press_home()
            else:
                quick_log_warning("  Could not launch TikTok app")
                self.warnings += 1
        else:
            quick_log_error(f"  TikTok app is NOT installed")
            quick_log_error(f"  Please install TikTok from Google Play Store")
            self.checks_failed += 1

    def check_directory_structure(self) -> bool:
        """Check if required directories exist."""
        self.print_header("Checking Directory Structure")

        directories = [
            (VIDEOS_FOLDER, "Videos folder"),
            (LOGS_DIR, "Logs folder"),
            (os.path.dirname(UPLOAD_QUEUE_CSV), "Data folder"),
        ]

        all_exist = True

        for directory, description in directories:
            if os.path.exists(directory):
                quick_log_success(f"{description}: {directory}")
                self.checks_passed += 1
            else:
                quick_log_warning(f"{description} does NOT exist: {directory}")
                quick_log_info(f"  Creating directory...")
                try:
                    os.makedirs(directory, exist_ok=True)
                    quick_log_success(f"  Created: {directory}")
                    self.checks_passed += 1
                except Exception as e:
                    quick_log_error(f"  Failed to create: {str(e)}")
                    self.checks_failed += 1
                    all_exist = False

        return all_exist

    def check_config_devices(self):
        """Check device configurations in config.py."""
        self.print_header("Checking Device Configurations")

        if not DEVICES:
            quick_log_error("No devices configured in config.py")
            self.checks_failed += 1
            return

        quick_log_info(f"Found {len(DEVICES)} configured device(s):")

        for device_key, device_config in DEVICES.items():
            print(f"\n  {device_key}:")
            quick_log_info(f"    Name: {device_config['name']}")
            quick_log_info(f"    ADB ID: {device_config['adb_id']}")
            quick_log_info(f"    Resolution: {device_config['resolution']}")
            quick_log_info(f"    Accounts: {len(device_config['accounts'])}")

            # Check if ADB ID is placeholder
            if 'ID' in device_config['adb_id'].upper() and device_config['adb_id'].isupper():
                quick_log_warning(f"    ADB ID looks like a placeholder - please update in config.py")
                quick_log_warning(f"    Run 'adb devices' to get actual device ID")
                self.warnings += 1

        self.checks_passed += len(DEVICES)

    def check_upload_queue(self):
        """Check if upload queue CSV exists."""
        self.print_header("Checking Upload Queue")

        if os.path.exists(UPLOAD_QUEUE_CSV):
            quick_log_success(f"Upload queue exists: {UPLOAD_QUEUE_CSV}")

            try:
                import pandas as pd
                df = pd.read_csv(UPLOAD_QUEUE_CSV)
                quick_log_info(f"  Rows: {len(df)}")
                quick_log_info(f"  Columns: {', '.join(df.columns)}")
                self.checks_passed += 1
            except Exception as e:
                quick_log_error(f"  Error reading CSV: {str(e)}")
                self.checks_failed += 1
        else:
            quick_log_warning(f"Upload queue does NOT exist: {UPLOAD_QUEUE_CSV}")
            quick_log_info("  This is normal for first-time setup")
            quick_log_info("  Create CSV with columns: video_file, caption, hashtags, account")
            self.warnings += 1

    def print_summary(self):
        """Print final summary."""
        self.print_header("Setup Check Summary")

        total_checks = self.checks_passed + self.checks_failed

        print(f"Total Checks: {total_checks}")
        print(f"Passed: {self.checks_passed} ✓")
        print(f"Failed: {self.checks_failed} ✗")
        print(f"Warnings: {self.warnings} ⚠")
        print()

        if self.checks_failed == 0:
            quick_log_success("=" * 70)
            quick_log_success(" " * 15 + "SYSTEM IS READY TO USE!")
            quick_log_success("=" * 70)
            quick_log_info("\nNext steps:")
            quick_log_info("  1. Update device ADB IDs in config.py (if needed)")
            quick_log_info("  2. Find coordinates using: python coordinate_finder.py")
            quick_log_info("  3. Create upload queue CSV")
            quick_log_info("  4. Run automation: python main.py")
        else:
            quick_log_error("=" * 70)
            quick_log_error(" " * 10 + "SYSTEM IS NOT READY - FIX ISSUES ABOVE")
            quick_log_error("=" * 70)
            quick_log_info("\nPlease fix the failed checks and run this script again")

        if self.warnings > 0:
            quick_log_warning(f"\nNote: There are {self.warnings} warning(s) that should be reviewed")

    def run_all_checks(self):
        """Run all setup checks."""
        print("\n" + "=" * 70)
        print(" " * 15 + "TikTok Automation Setup Checker")
        print("=" * 70)

        # Check ADB
        adb_ok = self.check_adb_installation()

        # Check Python dependencies
        deps_ok = self.check_python_dependencies()

        # Check directories
        self.check_directory_structure()

        # Check config
        self.check_config_devices()

        # Check upload queue
        self.check_upload_queue()

        if not adb_ok:
            quick_log_error("\nCannot proceed without ADB - please install ADB first")
            self.print_summary()
            return

        # Check connected devices
        connected_devices = self.check_device_connections()

        if connected_devices:
            # Test each connected device
            self.print_header("Testing Connected Devices")

            for device_id, status in connected_devices:
                if status == 'device':
                    # Find device name from config or use ID
                    device_name = device_id
                    for device_key, device_config in DEVICES.items():
                        if device_config['adb_id'] == device_id:
                            device_name = device_config['name']
                            break

                    # Test device
                    self.check_device_details(device_id, device_name)
                    self.check_tiktok_app(device_id, device_name)

        # Print summary
        self.print_summary()


def main():
    """Main entry point."""
    checker = SetupChecker()
    checker.run_all_checks()


if __name__ == '__main__':
    main()
