"""
TikTok Uploader - Core Upload Logic
Handles the complete upload flow using ADB
"""

import time
import random
from pathlib import Path
from typing import Optional, Dict
from datetime import datetime
import config
from device_controller import DeviceController
from logger import logger


class TikTokUploader:
    """Handles TikTok video uploads via ADB"""

    def __init__(self, device_controller: DeviceController):
        """Initialize uploader with device controller"""
        self.device = device_controller
        self.coords = config.COORDINATES
        self.timings = config.TIMINGS

    def _wait(self, duration_ms: int):
        """Wait with optional randomization"""
        duration = duration_ms

        if config.UPLOAD_CONFIG['randomize_timing']:
            variance = config.UPLOAD_CONFIG['timing_variance']
            duration = int(duration * (1 + random.uniform(-variance, variance)))

        time.sleep(duration / 1000)

    def _random_delay(self, min_ms: int, max_ms: int):
        """Random delay for human-like behavior"""
        delay = random.randint(min_ms, max_ms)
        time.sleep(delay / 1000)

    # ════════════════════════════════════════════════════════════════════════════
    # ACCOUNT SWITCHING
    # ════════════════════════════════════════════════════════════════════════════

    def switch_account(self, target_account_index: int) -> bool:
        """
        Switch to a different TikTok account
        target_account_index: 0-based index of account in the switch list
        """
        logger.info(f"Switching to account index {target_account_index}")

        try:
            # Tap profile tab
            self.device.tap(*self.coords['profile_tab'])
            self._wait(self.timings['screen_load'])

            # Tap menu button (top right)
            self.device.tap(*self.coords['menu_button'])
            self._wait(self.timings['tap_delay'])

            # Tap "Switch account" option
            self.device.tap(*self.coords['switch_account'])
            self._wait(self.timings['screen_load'])

            # Tap target account from list
            account_y = (
                self.coords['account_list_start'][1] +
                (target_account_index * self.coords['account_spacing'])
            )
            self.device.tap(
                self.coords['account_list_start'][0],
                account_y
            )

            self._wait(self.timings['account_switch'])

            # Go back to home
            self.device.tap(*self.coords['home_tab'])
            self._wait(self.timings['screen_load'])

            logger.info(f"Successfully switched to account index {target_account_index}")
            return True

        except Exception as e:
            logger.error(f"Failed to switch account: {e}")
            return False

    # ════════════════════════════════════════════════════════════════════════════
    # VIDEO UPLOAD
    # ════════════════════════════════════════════════════════════════════════════

    def upload_video(self, video_path: str, caption: str = None,
                    hashtags: str = None, screenshot_on_error: bool = True) -> bool:
        """
        Upload a single video to TikTok

        Args:
            video_path: Local path to video file
            caption: Video caption (optional)
            hashtags: Hashtags to add (optional)
            screenshot_on_error: Take screenshot on failure

        Returns:
            bool: True if upload successful, False otherwise
        """
        video_path = Path(video_path)
        video_name = video_path.name

        logger.upload_start(self.device.device_serial, "current_account", video_name)

        start_time = time.time()

        try:
            # Step 1: Push video to device
            remote_path = f"{config.TIKTOK_CONFIG['video_path_on_device']}{video_name}"
            logger.debug(f"Pushing video to device: {remote_path}")

            if not self.device.push_file(str(video_path), remote_path):
                raise Exception("Failed to push video to device")

            self._wait(self.timings['tap_delay'])

            # Step 2: Open upload screen
            logger.debug("Opening upload screen...")

            # Tap upload button (bottom center +)
            self.device.tap(*self.coords['upload_button'])
            self._wait(self.timings['screen_load'])

            # Tap "Upload" option
            self.device.tap(*self.coords['upload_option'])
            self._wait(self.timings['screen_load'])

            # Step 3: Select video from gallery
            logger.debug("Selecting video from gallery...")

            # Tap on first video (should be our uploaded video)
            self.device.tap(*self.coords['select_video'])
            self._wait(self.timings['tap_delay'])

            # Tap "Next" button
            self.device.tap(*self.coords['next_button'])
            self._wait(self.timings['video_processing'])

            # Step 4: Add caption and hashtags
            logger.debug("Adding caption and hashtags...")

            # Generate caption if not provided
            if caption is None:
                caption = random.choice(config.CAPTION_TEMPLATES)

            # Generate hashtags if not provided
            if hashtags is None:
                hashtags = random.choice(config.HASHTAG_POOLS['general'])

            # Combine caption and hashtags
            full_caption = f"{caption} {hashtags}"

            # Tap caption field
            self.device.tap(*self.coords['caption_field'])
            self._wait(self.timings['tap_delay'])

            # Clear any existing text
            self.device._run_adb_command([
                'shell', 'input', 'keyevent', 'KEYCODE_MOVE_END'
            ])
            for _ in range(50):  # Clear up to 50 characters
                self.device._run_adb_command([
                    'shell', 'input', 'keyevent', 'KEYCODE_DEL'
                ])

            # Input caption
            self.device.input_text(full_caption)
            self._wait(self.timings['tap_delay'])

            # Step 5: Post the video
            logger.debug("Posting video...")

            # Tap "Post" button
            self.device.tap(*self.coords['post_button'])
            self._wait(self.timings['video_upload'])

            # Step 6: Wait for upload to complete
            logger.debug("Waiting for upload to complete...")
            self._wait(self.timings['video_processing'])

            # Step 7: Clean up - delete video from device
            if config.UPLOAD_CONFIG['cleanup_after_upload']:
                self.device.delete_file(remote_path)

            # Go back to home
            self.device.tap(*self.coords['home_tab'])
            self._wait(self.timings['screen_load'])

            # Calculate upload duration
            duration = time.time() - start_time

            logger.upload_success(
                self.device.device_serial,
                "current_account",
                video_name,
                duration
            )

            return True

        except Exception as e:
            duration = time.time() - start_time
            logger.upload_failed(
                self.device.device_serial,
                "current_account",
                video_name,
                str(e)
            )

            # Take screenshot for debugging
            if screenshot_on_error and config.UPLOAD_CONFIG['screenshot_on_error']:
                screenshot_path = (
                    config.LOGS_DIR /
                    f"error_{datetime.now():%Y%m%d_%H%M%S}.png"
                )
                self.device.screenshot(str(screenshot_path))
                logger.debug(f"Screenshot saved: {screenshot_path}")

            # Try to recover to home screen
            try:
                self.device.press_back()
                self.device.press_back()
                self.device.tap(*self.coords['home_tab'])
            except:
                pass

            return False

    # ════════════════════════════════════════════════════════════════════════════
    # BATCH UPLOAD
    # ════════════════════════════════════════════════════════════════════════════

    def upload_batch(self, video_paths: list, captions: list = None,
                    hashtags_list: list = None) -> Dict[str, any]:
        """
        Upload multiple videos in sequence

        Returns:
            dict: {
                'total': int,
                'successful': int,
                'failed': int,
                'results': list
            }
        """
        total = len(video_paths)
        successful = 0
        failed = 0
        results = []

        logger.info(f"Starting batch upload of {total} videos")

        for i, video_path in enumerate(video_paths):
            caption = captions[i] if captions and i < len(captions) else None
            hashtags = hashtags_list[i] if hashtags_list and i < len(hashtags_list) else None

            logger.info(f"Uploading video {i+1}/{total}: {Path(video_path).name}")

            # Upload video
            success = self.upload_video(video_path, caption, hashtags)

            results.append({
                'video': Path(video_path).name,
                'success': success,
                'timestamp': datetime.now().isoformat()
            })

            if success:
                successful += 1
            else:
                failed += 1

            # Add delay between uploads (except for last video)
            if i < total - 1:
                delay = random.randint(
                    config.TIMINGS['safety_delay_min'],
                    config.TIMINGS['safety_delay_max']
                )
                logger.info(f"Waiting {delay/1000:.0f}s before next upload...")
                time.sleep(delay / 1000)

        logger.info(
            f"Batch upload complete: {successful}/{total} successful, {failed} failed"
        )

        return {
            'total': total,
            'successful': successful,
            'failed': failed,
            'results': results
        }

    # ════════════════════════════════════════════════════════════════════════════
    # VERIFICATION
    # ════════════════════════════════════════════════════════════════════════════

    def verify_upload(self) -> bool:
        """
        Verify that the video was uploaded successfully
        (Check profile for latest video)
        """
        try:
            # Go to profile
            self.device.tap(*self.coords['profile_tab'])
            self._wait(self.timings['screen_load'])

            # Take screenshot of profile
            screenshot_path = config.LOGS_DIR / f"verify_{datetime.now():%Y%m%d_%H%M%S}.png"
            self.device.screenshot(str(screenshot_path))

            # Go back to home
            self.device.tap(*self.coords['home_tab'])
            self._wait(self.timings['screen_load'])

            # TODO: Implement OCR or image recognition to verify video count changed

            return True

        except Exception as e:
            logger.error(f"Verification failed: {e}")
            return False

    # ════════════════════════════════════════════════════════════════════════════
    # APP MANAGEMENT
    # ════════════════════════════════════════════════════════════════════════════

    def restart_app(self):
        """Restart TikTok app"""
        logger.info("Restarting TikTok app...")
        self.device.close_tiktok()
        time.sleep(2)
        self.device.launch_tiktok()

    def prepare_for_upload(self) -> bool:
        """Prepare device and app for uploading"""
        logger.info("Preparing device for upload...")

        try:
            # Wake screen and unlock
            self.device.wake_screen()
            self.device.unlock_screen()

            # Launch TikTok if not running
            if not self.device.is_app_running():
                if not self.device.launch_tiktok():
                    return False

            # Go to home tab
            self.device.tap(*self.coords['home_tab'])
            self._wait(self.timings['screen_load'])

            logger.info("Device ready for upload")
            return True

        except Exception as e:
            logger.error(f"Failed to prepare device: {e}")
            return False


if __name__ == "__main__":
    # Test uploader
    from device_controller import list_connected_devices

    devices = list_connected_devices()

    if devices:
        print(f"Testing with device: {devices[0]}")
        controller = DeviceController(devices[0])
        uploader = TikTokUploader(controller)

        # Test preparation
        if uploader.prepare_for_upload():
            print("✓ Device prepared successfully")
        else:
            print("✗ Failed to prepare device")
    else:
        print("No devices connected")
