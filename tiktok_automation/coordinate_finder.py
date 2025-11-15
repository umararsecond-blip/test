"""
TikTok Automation System - Coordinate Finder Tool
=================================================

This interactive tool helps you find the correct screen coordinates
for TikTok buttons on each device.

Usage:
    python coordinate_finder.py
"""

import sys
import os
import subprocess
import time
from typing import Optional, Tuple, Dict, List

from device_controller import DeviceController, get_connected_devices, is_adb_installed
from logger import quick_log_info, quick_log_error, quick_log_success, quick_log_warning
from config import DEVICES, TIKTOK_COORDS


class CoordinateFinder:
    """
    Interactive tool to find and test screen coordinates for TikTok automation.
    """

    def __init__(self, device_id: str, device_name: str):
        """
        Initialize coordinate finder.

        Args:
            device_id: ADB device ID
            device_name: Human-readable device name
        """
        self.device_id = device_id
        self.device_name = device_name
        self.controller = DeviceController(device_id, device_name)

        # Coordinates we need to find
        self.required_coords = [
            ('home_plus_button', 'The big + button at bottom center'),
            ('upload_button', '"Upload" option after tapping +'),
            ('select_video', 'First video in gallery (top-left)'),
            ('next_button', '"Next" button (top-right)'),
            ('caption_field', 'Caption text input field'),
            ('post_button', '"Post" button (top-right)'),
            ('drafts_button', '"Drafts" button (top-left)'),
            ('back_button', 'Back arrow (top-left)'),
            ('profile_icon', 'Profile icon (bottom-right)'),
            ('menu_icon', 'Three dots menu (top-right)'),
            ('switch_account_button', '"Switch account" in menu'),
        ]

        # Found coordinates
        self.found_coords: Dict[str, Tuple[int, int]] = {}

    def print_menu(self):
        """Print main menu."""
        print("\n" + "=" * 70)
        print(f"Coordinate Finder - {self.device_name}")
        print("=" * 70)
        print("\nOptions:")
        print("  1. Monitor tap coordinates (shows X,Y when you tap screen)")
        print("  2. Test specific coordinate (tap to verify position)")
        print("  3. Find all TikTok buttons (guided walkthrough)")
        print("  4. View current coordinates")
        print("  5. Export coordinates to config format")
        print("  6. Take screenshot")
        print("  0. Exit")
        print()

    def monitor_taps(self):
        """
        Monitor and display tap coordinates in real-time.

        This uses 'adb shell getevent' to capture touch events.
        """
        quick_log_info("Monitoring tap coordinates...")
        quick_log_info("Tap anywhere on the device screen")
        quick_log_info("Press Ctrl+C to stop")
        quick_log_info("")

        try:
            # Start getevent process
            process = subprocess.Popen(
                ['adb', '-s', self.device_id, 'shell', 'getevent'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1
            )

            x, y = 0, 0
            last_x, last_y = 0, 0

            for line in process.stdout:
                # Parse touch event lines
                # Format: /dev/input/eventX: type code value
                if '/dev/input/event' not in line:
                    continue

                parts = line.strip().split()
                if len(parts) < 4:
                    continue

                event_type = parts[1]
                event_code = parts[2]
                event_value = parts[3]

                # ABS_MT_POSITION_X (0035)
                if event_code == '0035':
                    x = int(event_value, 16)

                # ABS_MT_POSITION_Y (0036)
                elif event_code == '0036':
                    y = int(event_value, 16)

                # BTN_TOUCH or ABS_MT_TRACKING_ID release (indicates tap complete)
                elif event_code in ['014a', '0039'] and event_value == '00000000':
                    # Only print if coordinates changed (avoid duplicates)
                    if x != last_x or y != last_y:
                        print(f"Tap detected: X={x}, Y={y}")
                        last_x, last_y = x, y

        except KeyboardInterrupt:
            quick_log_info("\nMonitoring stopped")
            if 'process' in locals():
                process.terminate()

        except Exception as e:
            quick_log_error(f"Error monitoring taps: {str(e)}")
            quick_log_warning("Note: getevent may require root access on some devices")
            quick_log_warning("Alternative: Use 'adb shell input tap X Y' to test coordinates")

    def test_coordinate(self):
        """Test a specific coordinate by tapping it."""
        print("\nTest Coordinate")
        print("-" * 70)

        try:
            x_input = input("Enter X coordinate: ").strip()
            y_input = input("Enter Y coordinate: ").strip()

            x = int(x_input)
            y = int(y_input)

            quick_log_info(f"Tapping at ({x}, {y})...")

            success = self.controller.tap(x, y)

            if success:
                quick_log_success("Tap executed successfully")
                quick_log_info("Did the tap hit the correct location? (Observe device)")
            else:
                quick_log_error("Failed to execute tap")

        except ValueError:
            quick_log_error("Invalid coordinates. Please enter numbers only.")
        except KeyboardInterrupt:
            quick_log_info("\nCancelled")

    def guided_walkthrough(self):
        """
        Guided walkthrough to find all required coordinates.
        """
        quick_log_info("Guided Coordinate Walkthrough")
        quick_log_info("=" * 70)
        quick_log_info("\nThis will guide you through finding all required coordinates.")
        quick_log_info("For each button, you'll:")
        quick_log_info("  1. Tap the button on your device")
        quick_log_info("  2. Note the coordinates from monitoring (or estimate)")
        quick_log_info("  3. Enter the coordinates")
        quick_log_info("  4. Verify by testing the tap\n")

        # Get screen size for reference
        screen_size = self.controller.get_screen_size()
        if screen_size:
            width, height = screen_size
            quick_log_info(f"Device screen size: {width}x{height}")
            quick_log_info(f"Center point: ({width//2}, {height//2})\n")

        for coord_name, description in self.required_coords:
            print("\n" + "-" * 70)
            print(f"Finding: {coord_name}")
            print(f"Description: {description}")
            print("-" * 70)

            # Provide hints based on coordinate name
            self._provide_hints(coord_name, screen_size)

            while True:
                try:
                    print("\nOptions:")
                    print("  1. Enter coordinates manually")
                    print("  2. Use estimated coordinates (based on screen size)")
                    print("  3. Skip this coordinate")
                    print("  0. Exit walkthrough")

                    choice = input("\nChoice: ").strip()

                    if choice == '0':
                        quick_log_info("Walkthrough cancelled")
                        return
                    elif choice == '3':
                        quick_log_warning(f"Skipped: {coord_name}")
                        break
                    elif choice == '2':
                        # Provide estimated coordinates
                        estimated = self._estimate_coordinate(coord_name, screen_size)
                        if estimated:
                            x, y = estimated
                            quick_log_info(f"Estimated coordinates: ({x}, {y})")

                            # Test the coordinates
                            test = input("Test these coordinates? (y/n): ").strip().lower()
                            if test == 'y':
                                quick_log_info("Tapping...")
                                self.controller.tap(x, y)
                                time.sleep(1)

                                confirm = input("Did it work? (y/n): ").strip().lower()
                                if confirm == 'y':
                                    self.found_coords[coord_name] = (x, y)
                                    quick_log_success(f"Saved: {coord_name} = ({x}, {y})")
                                    break
                        else:
                            quick_log_warning("Cannot estimate coordinates for this button")

                    elif choice == '1':
                        # Manual entry
                        x_input = input("Enter X coordinate: ").strip()
                        y_input = input("Enter Y coordinate: ").strip()

                        x = int(x_input)
                        y = int(y_input)

                        # Test the coordinates
                        quick_log_info("Testing coordinates...")
                        self.controller.tap(x, y)
                        time.sleep(1)

                        confirm = input("Did it work? (y/n): ").strip().lower()
                        if confirm == 'y':
                            self.found_coords[coord_name] = (x, y)
                            quick_log_success(f"Saved: {coord_name} = ({x}, {y})")
                            break
                        else:
                            retry = input("Try different coordinates? (y/n): ").strip().lower()
                            if retry != 'y':
                                break

                except ValueError:
                    quick_log_error("Invalid input. Please enter numbers only.")
                except KeyboardInterrupt:
                    quick_log_info("\nWalkthrough cancelled")
                    return

        # Summary
        print("\n" + "=" * 70)
        print("Walkthrough Complete")
        print("=" * 70)
        quick_log_info(f"Found {len(self.found_coords)} coordinates")

        if self.found_coords:
            print("\nFound coordinates:")
            for name, (x, y) in self.found_coords.items():
                print(f"  {name}: ({x}, {y})")

    def _provide_hints(self, coord_name: str, screen_size: Optional[Tuple[int, int]]):
        """
        Provide hints for finding a specific coordinate.

        Args:
            coord_name: Name of coordinate
            screen_size: Device screen size (width, height)
        """
        if not screen_size:
            return

        width, height = screen_size

        hints = {
            'home_plus_button': f"Usually at bottom center, around ({width//2}, {int(height*0.95)})",
            'upload_button': f"After tapping +, usually center-left, around ({width//2}, {int(height*0.7)})",
            'select_video': f"Top-left of gallery, around ({int(width*0.15)}, {int(height*0.15)})",
            'next_button': f"Top-right, around ({int(width*0.9)}, {int(height*0.05)})",
            'caption_field': f"Center of screen, around ({width//2}, {int(height*0.35)})",
            'post_button': f"Top-right, around ({int(width*0.85)}, {int(height*0.05)})",
            'drafts_button': f"Top-left, around ({int(width*0.15)}, {int(height*0.05)})",
            'back_button': f"Top-left corner, around ({int(width*0.05)}, {int(height*0.05)})",
            'profile_icon': f"Bottom-right, around ({int(width*0.9)}, {int(height*0.95)})",
            'menu_icon': f"Top-right, around ({int(width*0.9)}, {int(height*0.05)})",
            'switch_account_button': f"Center of menu, around ({width//2}, {int(height*0.5)})",
        }

        if coord_name in hints:
            quick_log_info(f"Hint: {hints[coord_name]}")

    def _estimate_coordinate(self, coord_name: str, screen_size: Optional[Tuple[int, int]]) -> Optional[Tuple[int, int]]:
        """
        Estimate coordinate based on screen size and button position.

        Args:
            coord_name: Name of coordinate
            screen_size: Device screen size (width, height)

        Returns:
            Estimated (x, y) coordinates, or None if cannot estimate
        """
        if not screen_size:
            return None

        width, height = screen_size

        estimates = {
            'home_plus_button': (width // 2, int(height * 0.94)),
            'upload_button': (width // 2, int(height * 0.75)),
            'select_video': (int(width * 0.17), int(height * 0.17)),
            'next_button': (int(width * 0.9), int(height * 0.05)),
            'caption_field': (width // 2, int(height * 0.35)),
            'post_button': (int(width * 0.83), int(height * 0.05)),
            'drafts_button': (int(width * 0.17), int(height * 0.05)),
            'back_button': (int(width * 0.05), int(height * 0.05)),
            'profile_icon': (int(width * 0.9), int(height * 0.94)),
            'menu_icon': (int(width * 0.9), int(height * 0.05)),
            'switch_account_button': (width // 2, int(height * 0.52)),
        }

        return estimates.get(coord_name)

    def view_coordinates(self):
        """View currently found coordinates."""
        print("\n" + "=" * 70)
        print("Current Coordinates")
        print("=" * 70)

        if not self.found_coords:
            quick_log_warning("No coordinates found yet")
            return

        for name, (x, y) in sorted(self.found_coords.items()):
            print(f"  {name:30s}: ({x:4d}, {y:4d})")

    def export_coordinates(self):
        """Export coordinates in config.py format."""
        if not self.found_coords:
            quick_log_warning("No coordinates to export")
            return

        print("\n" + "=" * 70)
        print("Export Coordinates")
        print("=" * 70)

        print("\nCopy this into your config.py:")
        print("\n```python")
        print(f'"device_name": {{  # {self.device_name}')

        for name, (x, y) in sorted(self.found_coords.items()):
            print(f'    "{name}": ({x}, {y}),')

        print("}")
        print("```\n")

        # Optionally save to file
        save = input("Save to file? (y/n): ").strip().lower()
        if save == 'y':
            filename = f"coordinates_{self.device_id}.txt"
            with open(filename, 'w') as f:
                f.write(f"# Coordinates for {self.device_name}\n")
                f.write(f"# Device ID: {self.device_id}\n\n")

                for name, (x, y) in sorted(self.found_coords.items()):
                    f.write(f'"{name}": ({x}, {y}),\n')

            quick_log_success(f"Saved to: {filename}")

    def take_screenshot(self):
        """Take a screenshot of the device."""
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"screenshot_{self.device_id}_{timestamp}.png"

        quick_log_info("Taking screenshot...")

        success = self.controller.take_screenshot(filename)

        if success:
            quick_log_success(f"Screenshot saved: {filename}")
        else:
            quick_log_error("Failed to take screenshot")

    def run(self):
        """Run the interactive coordinate finder."""
        while True:
            self.print_menu()

            try:
                choice = input("Choice: ").strip()

                if choice == '1':
                    self.monitor_taps()
                elif choice == '2':
                    self.test_coordinate()
                elif choice == '3':
                    self.guided_walkthrough()
                elif choice == '4':
                    self.view_coordinates()
                elif choice == '5':
                    self.export_coordinates()
                elif choice == '6':
                    self.take_screenshot()
                elif choice == '0':
                    quick_log_info("Exiting...")
                    break
                else:
                    quick_log_warning("Invalid choice")

            except KeyboardInterrupt:
                print("\n")
                quick_log_info("Exiting...")
                break
            except Exception as e:
                quick_log_error(f"Error: {str(e)}")


def select_device() -> Optional[Tuple[str, str]]:
    """
    Let user select a device from connected devices.

    Returns:
        Tuple of (device_id, device_name) or None if cancelled
    """
    devices = get_connected_devices()

    if not devices:
        quick_log_error("No devices connected")
        return None

    print("\nConnected Devices:")
    for idx, (device_id, status) in enumerate(devices, 1):
        print(f"  {idx}. {device_id} ({status})")

    print()

    try:
        choice = input("Select device number (or 0 to cancel): ").strip()

        if choice == '0':
            return None

        idx = int(choice) - 1

        if 0 <= idx < len(devices):
            device_id, status = devices[idx]

            # Ask for device name
            device_name = input(f"Enter a name for this device (or press Enter for '{device_id}'): ").strip()
            if not device_name:
                device_name = device_id

            return device_id, device_name
        else:
            quick_log_error("Invalid device number")
            return None

    except ValueError:
        quick_log_error("Invalid input")
        return None
    except KeyboardInterrupt:
        print("\n")
        return None


def main():
    """Main entry point."""
    print("\n" + "=" * 70)
    print(" " * 20 + "Coordinate Finder Tool")
    print("=" * 70 + "\n")

    # Check if ADB is installed
    if not is_adb_installed():
        quick_log_error("ADB is not installed or not in PATH")
        return

    # Select device
    result = select_device()
    if not result:
        quick_log_info("Cancelled")
        return

    device_id, device_name = result

    # Run coordinate finder
    finder = CoordinateFinder(device_id, device_name)
    finder.run()


if __name__ == '__main__':
    main()
