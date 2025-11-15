"""
TikTok Automation System - Upload Logic
=======================================

This module contains the core upload logic for TikTok automation.
It orchestrates the complete workflow from video transfer to posting.
"""

import os
import time
import random
from typing import Optional, Dict, Tuple
from datetime import datetime

from device_controller import DeviceController
from logger import UploadLogger
from config import (
    TIKTOK_COORDS,
    TIKTOK_PACKAGE,
    POSTING_MODE,
    ACCOUNT_SWITCHING_MODE,
    DEVICE_VIDEO_PATH,
    TAP_DELAY_MIN,
    TAP_DELAY_MAX,
    TYPE_DELAY_MIN,
    TYPE_DELAY_MAX,
    APP_LAUNCH_DELAY,
    FILE_TRANSFER_DELAY,
    SCREEN_CHANGE_DELAY,
    MANUAL_SWITCH_PROMPT_DELAY,
    MANUAL_SWITCH_TIMEOUT,
    MAX_RETRY_ATTEMPTS,
    RETRY_DELAY,
    SCREENSHOT_ON_ERROR,
    LOGS_DIR,
    AUTO_WAKE_UNLOCK
)


class TikTokUploader:
    """
    Main class for uploading videos to TikTok via ADB automation.

    This class handles the complete upload workflow:
    1. Prepare device (wake, unlock)
    2. Transfer video to device
    3. Open TikTok app
    4. Navigate upload flow
    5. Select video from gallery
    6. Add caption and hashtags
    7. Save as draft or post
    """

    def __init__(
        self,
        device_id: str,
        device_key: str,
        device_name: str,
        logger: UploadLogger
    ):
        """
        Initialize the uploader.

        Args:
            device_id: ADB device ID
            device_key: Device key from config (e.g., 'device1')
            device_name: Human-readable device name
            logger: Logger instance
        """
        self.device_id = device_id
        self.device_key = device_key
        self.device_name = device_name
        self.logger = logger

        # Initialize device controller
        self.controller = DeviceController(device_id, device_name)

        # Get coordinates for this device
        if device_key not in TIKTOK_COORDS:
            raise ValueError(f"No coordinates configured for {device_key}")

        self.coords = TIKTOK_COORDS[device_key]

        # Track current account
        self.current_account = None

        # Upload statistics
        self.upload_count = 0
        self.success_count = 0
        self.failure_count = 0

    def _random_delay(self, min_delay: float = TAP_DELAY_MIN, max_delay: float = TAP_DELAY_MAX):
        """
        Wait for a random duration to appear more human-like.

        Args:
            min_delay: Minimum delay in seconds
            max_delay: Maximum delay in seconds
        """
        delay = random.uniform(min_delay, max_delay)
        time.sleep(delay)

    def _tap_coord(self, coord_name: str, description: str = "") -> bool:
        """
        Tap a coordinate from the config.

        Args:
            coord_name: Name of coordinate in config (e.g., 'home_plus_button')
            description: Optional description for logging

        Returns:
            True if successful, False otherwise
        """
        if coord_name not in self.coords:
            self.logger.error(f"Coordinate '{coord_name}' not found in config for {self.device_key}")
            return False

        x, y = self.coords[coord_name]

        action_desc = description or coord_name
        self.logger.log_device_action(self.device_name, f"Tap {action_desc}", f"({x}, {y})")

        success = self.controller.tap(x, y)
        if not success:
            self.logger.error(f"Failed to tap {coord_name}")
            return False

        self._random_delay()
        return True

    def prepare_device(self) -> bool:
        """
        Prepare device for upload (wake, unlock, go to home screen).

        Returns:
            True if successful, False otherwise
        """
        self.logger.info(f"[{self.device_name}] Preparing device...")

        # Check if device is connected
        if not self.controller.is_connected():
            self.logger.error(f"Device {self.device_name} is not connected")
            return False

        # Wake and unlock if configured
        if AUTO_WAKE_UNLOCK:
            self.logger.debug(f"Waking and unlocking {self.device_name}")
            if not self.controller.wake_screen():
                self.logger.warning("Failed to wake screen")

            time.sleep(1)

            if not self.controller.unlock_screen():
                self.logger.warning("Failed to unlock screen (may require manual unlock)")

            time.sleep(1)

        # Go to home screen
        self.logger.debug("Going to home screen")
        self.controller.press_home()
        time.sleep(2)

        self.logger.success(f"[{self.device_name}] Device prepared")
        return True

    def transfer_video(self, local_video_path: str) -> Tuple[bool, Optional[str]]:
        """
        Transfer video file to device.

        Args:
            local_video_path: Path to video file on computer

        Returns:
            Tuple of (success: bool, remote_path: Optional[str])
        """
        if not os.path.exists(local_video_path):
            self.logger.error(f"Video file not found: {local_video_path}")
            return False, None

        # Generate remote path on device
        video_filename = os.path.basename(local_video_path)
        remote_path = DEVICE_VIDEO_PATH + video_filename

        self.logger.info(f"[{self.device_name}] Transferring video: {video_filename}")
        self.logger.debug(f"Local: {local_video_path}")
        self.logger.debug(f"Remote: {remote_path}")

        # Transfer file
        success = self.controller.push_file(local_video_path, remote_path)

        if not success:
            self.logger.error("Failed to transfer video to device")
            return False, None

        # Wait for file to be accessible
        time.sleep(FILE_TRANSFER_DELAY)

        self.logger.success(f"[{self.device_name}] Video transferred successfully")
        return True, remote_path

    def open_tiktok(self) -> bool:
        """
        Open TikTok app.

        Returns:
            True if successful, False otherwise
        """
        self.logger.info(f"[{self.device_name}] Opening TikTok app...")

        # Launch app
        success = self.controller.start_app(TIKTOK_PACKAGE)

        if not success:
            self.logger.error("Failed to launch TikTok app")
            return False

        # Wait for app to load
        self.logger.debug(f"Waiting {APP_LAUNCH_DELAY}s for app to load")
        time.sleep(APP_LAUNCH_DELAY)

        self.logger.success(f"[{self.device_name}] TikTok app opened")
        return True

    def start_upload_flow(self) -> bool:
        """
        Start the upload flow by tapping the + button.

        Returns:
            True if successful, False otherwise
        """
        self.logger.info(f"[{self.device_name}] Starting upload flow...")

        # Tap the + button at bottom center
        if not self._tap_coord('home_plus_button', 'Plus button'):
            return False

        time.sleep(SCREEN_CHANGE_DELAY)

        # Tap "Upload" button
        if not self._tap_coord('upload_button', 'Upload button'):
            return False

        time.sleep(SCREEN_CHANGE_DELAY)

        self.logger.success(f"[{self.device_name}] Upload flow started")
        return True

    def select_video_from_gallery(self) -> bool:
        """
        Select the first video from gallery (most recent).

        Returns:
            True if successful, False otherwise
        """
        self.logger.info(f"[{self.device_name}] Selecting video from gallery...")

        # Tap first video in gallery
        if not self._tap_coord('select_video', 'First video in gallery'):
            return False

        time.sleep(2)

        # Tap "Next" button
        if not self._tap_coord('next_button', 'Next button'):
            return False

        time.sleep(SCREEN_CHANGE_DELAY)

        self.logger.success(f"[{self.device_name}] Video selected")
        return True

    def add_caption(self, caption: str, hashtags: str) -> bool:
        """
        Add caption and hashtags to the video.

        Args:
            caption: Video caption
            hashtags: Hashtags (space or comma separated)

        Returns:
            True if successful, False otherwise
        """
        self.logger.info(f"[{self.device_name}] Adding caption...")

        # Tap caption field
        if not self._tap_coord('caption_field', 'Caption field'):
            return False

        time.sleep(1)

        # Build full caption text
        full_caption = caption

        # Add hashtags if provided
        if hashtags:
            # Clean hashtags (ensure they start with #)
            hashtags_list = []
            for tag in hashtags.replace(',', ' ').split():
                tag = tag.strip()
                if tag:
                    if not tag.startswith('#'):
                        tag = '#' + tag
                    hashtags_list.append(tag)

            if hashtags_list:
                full_caption += ' ' + ' '.join(hashtags_list)

        self.logger.debug(f"Caption: {full_caption}")

        # Type the caption
        success = self.controller.type_text(full_caption)

        if not success:
            self.logger.error("Failed to type caption")
            return False

        self._random_delay(TYPE_DELAY_MIN, TYPE_DELAY_MAX)

        self.logger.success(f"[{self.device_name}] Caption added")
        return True

    def save_as_draft_or_post(self) -> bool:
        """
        Save video as draft or post immediately based on config.

        Returns:
            True if successful, False otherwise
        """
        if POSTING_MODE == 'draft':
            self.logger.info(f"[{self.device_name}] Saving as draft...")
            button_name = 'drafts_button'
            action_name = 'Drafts button'
        else:
            self.logger.info(f"[{self.device_name}] Posting video...")
            button_name = 'post_button'
            action_name = 'Post button'

        # Tap the appropriate button
        if not self._tap_coord(button_name, action_name):
            return False

        # Wait for operation to complete
        time.sleep(SCREEN_CHANGE_DELAY)

        self.logger.success(f"[{self.device_name}] Video {POSTING_MODE}ed successfully")
        return True

    def return_to_home(self) -> bool:
        """
        Return to TikTok home screen.

        Returns:
            True if successful, False otherwise
        """
        self.logger.debug(f"[{self.device_name}] Returning to home screen...")

        # Press back button multiple times to ensure we're at home
        for _ in range(3):
            self.controller.press_back()
            time.sleep(1)

        # Alternatively, restart the app
        # self.controller.stop_app(TIKTOK_PACKAGE)
        # time.sleep(2)
        # self.open_tiktok()

        return True

    def switch_account_manual(self, target_account: str) -> bool:
        """
        Switch to a different account manually (user switches, script waits).

        Args:
            target_account: Target account name

        Returns:
            True if user confirms switch, False otherwise
        """
        self.logger.log_account_switch(
            self.device_name,
            self.current_account or "Unknown",
            target_account,
            "manual"
        )

        self.logger.warning("=" * 70)
        self.logger.warning(f"MANUAL ACCOUNT SWITCH REQUIRED - {self.device_name}")
        self.logger.warning(f"Please switch to account: {target_account}")
        self.logger.warning("Press ENTER when ready to continue...")
        self.logger.warning("=" * 70)

        try:
            # Wait for user to press Enter
            input()
            self.current_account = target_account
            self.logger.success(f"Account switched to: {target_account}")
            return True

        except KeyboardInterrupt:
            self.logger.error("Account switch cancelled by user")
            return False

    def switch_account_auto(self, target_account: str) -> bool:
        """
        Switch to a different account automatically via taps.

        NOTE: This is experimental and may need coordinate adjustments.

        Args:
            target_account: Target account name

        Returns:
            True if successful, False otherwise
        """
        self.logger.log_account_switch(
            self.device_name,
            self.current_account or "Unknown",
            target_account,
            "auto"
        )

        # Go to profile
        if not self._tap_coord('profile_icon', 'Profile icon'):
            return False

        time.sleep(SCREEN_CHANGE_DELAY)

        # Tap menu icon
        if not self._tap_coord('menu_icon', 'Menu icon'):
            return False

        time.sleep(2)

        # Tap "Switch account"
        if not self._tap_coord('switch_account_button', 'Switch account'):
            return False

        time.sleep(2)

        # Tap the target account slot
        account_slot_key = f'account_slot_{target_account}'
        if account_slot_key not in self.coords:
            self.logger.error(f"No coordinate configured for {account_slot_key}")
            return False

        if not self._tap_coord(account_slot_key, f'Account {target_account}'):
            return False

        time.sleep(SCREEN_CHANGE_DELAY)

        # Return to home
        self.controller.press_home()
        time.sleep(2)

        self.current_account = target_account
        self.logger.success(f"Account switched to: {target_account}")
        return True

    def switch_account(self, target_account: str) -> bool:
        """
        Switch to a different account (uses configured mode).

        Args:
            target_account: Target account name

        Returns:
            True if successful, False otherwise
        """
        # If already on target account, no switch needed
        if self.current_account == target_account:
            self.logger.debug(f"Already on account: {target_account}")
            return True

        # Switch based on configured mode
        if ACCOUNT_SWITCHING_MODE == 'manual':
            return self.switch_account_manual(target_account)
        else:
            return self.switch_account_auto(target_account)

    def upload_video(
        self,
        video_path: str,
        caption: str,
        hashtags: str,
        account: str,
        retry_count: int = 0
    ) -> bool:
        """
        Complete workflow to upload a video to TikTok.

        Args:
            video_path: Path to video file on computer
            caption: Video caption
            hashtags: Hashtags
            account: Target TikTok account
            retry_count: Current retry attempt (for recursion)

        Returns:
            True if successful, False otherwise
        """
        upload_start_time = time.time()
        video_filename = os.path.basename(video_path)

        self.logger.log_upload_start(video_filename, account, self.device_name)
        self.upload_count += 1

        try:
            # Step 1: Prepare device
            if not self.prepare_device():
                raise Exception("Failed to prepare device")

            # Step 2: Transfer video
            success, remote_path = self.transfer_video(video_path)
            if not success:
                raise Exception("Failed to transfer video")

            # Step 3: Switch account if needed
            if not self.switch_account(account):
                raise Exception("Failed to switch account")

            # Step 4: Open TikTok
            if not self.open_tiktok():
                raise Exception("Failed to open TikTok")

            # Step 5: Start upload flow
            if not self.start_upload_flow():
                raise Exception("Failed to start upload flow")

            # Step 6: Select video from gallery
            if not self.select_video_from_gallery():
                raise Exception("Failed to select video")

            # Step 7: Add caption
            if not self.add_caption(caption, hashtags):
                raise Exception("Failed to add caption")

            # Step 8: Save as draft or post
            if not self.save_as_draft_or_post():
                raise Exception("Failed to save/post video")

            # Step 9: Return to home
            self.return_to_home()

            # Success!
            upload_duration = time.time() - upload_start_time
            self.logger.log_upload_success(
                video_filename,
                account,
                self.device_name,
                upload_duration
            )
            self.success_count += 1
            return True

        except Exception as e:
            # Upload failed
            error_message = str(e)
            self.logger.log_upload_failure(video_filename, account, self.device_name, error_message)
            self.failure_count += 1

            # Take screenshot for debugging if configured
            if SCREENSHOT_ON_ERROR:
                screenshot_path = os.path.join(
                    LOGS_DIR,
                    f"error_{self.device_key}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                )
                if self.controller.take_screenshot(screenshot_path):
                    self.logger.info(f"Error screenshot saved: {screenshot_path}")

            # Retry if we haven't exceeded max attempts
            if retry_count < MAX_RETRY_ATTEMPTS:
                self.logger.warning(f"Retrying upload... (Attempt {retry_count + 1}/{MAX_RETRY_ATTEMPTS})")
                time.sleep(RETRY_DELAY)

                # Reset device state
                self.controller.press_home()
                time.sleep(2)

                # Retry upload
                return self.upload_video(video_path, caption, hashtags, account, retry_count + 1)
            else:
                self.logger.error(f"Max retry attempts reached for {video_filename}")
                return False

    def get_statistics(self) -> Dict:
        """
        Get upload statistics for this device.

        Returns:
            Dictionary with statistics
        """
        return {
            'device': self.device_name,
            'total_uploads': self.upload_count,
            'successful': self.success_count,
            'failed': self.failure_count,
            'success_rate': (self.success_count / self.upload_count * 100) if self.upload_count > 0 else 0
        }

    def cleanup(self):
        """Clean up resources and return device to home screen."""
        self.logger.info(f"[{self.device_name}] Cleaning up...")
        self.controller.press_home()
        time.sleep(1)
        self.logger.info(f"[{self.device_name}] Cleanup complete")
