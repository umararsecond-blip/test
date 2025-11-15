"""
TikTok Automation - Upload Engine
Handles video upload process via ADB automation
"""

import time
import csv
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
import config
from device_controller import DeviceController
from database import Database
from logger import logger, PerformanceTracker


class TikTokUploader:
    """Automates TikTok video uploads using ADB"""

    def __init__(self, device_controller: DeviceController,
                 device_id: str, database: Database):
        self.device = device_controller
        self.device_id = device_id
        self.db = database
        self.coords = config.COORDINATES
        self.settings = config.UPLOAD_SETTINGS

        # Track current state
        self.current_account = None
        self.is_uploading = False
        self.upload_count_today = 0

    # ═══════════════════════════════════════════════════════════════════════════
    # ACCOUNT MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════════

    def switch_account(self, target_account: str) -> bool:
        """Switch to a different TikTok account"""
        if self.current_account == target_account:
            logger.debug(f"Already on account: {target_account}", device_id=self.device_id)
            return True

        try:
            logger.info(
                f"Switching account: {self.current_account} → {target_account}",
                device_id=self.device_id
            )

            # Navigate to profile
            self.device.tap(*self.coords["profile_button"])
            self.device.wait(2)

            # Open menu
            self.device.tap(*self.coords["menu_button"])
            self.device.wait(2)

            # Scroll down to find "Switch account" option
            self.device.scroll_down(distance=300)
            self.device.wait(1)

            # Tap "Switch account"
            self.device.tap(*self.coords["switch_account"])
            self.device.wait(2)

            # Select target account from list
            # Note: You may need to customize this based on account position
            self.device.tap(*self.coords["account_selector"])
            self.device.wait(self.settings["delay_account_switch"])

            # Go back to home
            self.device.tap(*self.coords["home_button"])
            self.device.wait(2)

            self.current_account = target_account
            self.db.update_account_status(
                target_account,
                self.device_id,
                "active",
                is_logged_in=True
            )

            return True

        except Exception as e:
            logger.error(
                f"Failed to switch account: {e}",
                device_id=self.device_id,
                exc_info=True
            )
            return False

    # ═══════════════════════════════════════════════════════════════════════════
    # UPLOAD PROCESS
    # ═══════════════════════════════════════════════════════════════════════════

    def upload_video(self, video_path: str, caption: str = None,
                    account_name: str = None) -> bool:
        """
        Upload a video to TikTok

        Args:
            video_path: Path to video file on computer
            caption: Video caption/description
            account_name: TikTok account to upload to

        Returns:
            True if successful, False otherwise
        """

        if caption is None:
            caption = self.settings["default_caption"]

        video_file = Path(video_path)
        if not video_file.exists():
            logger.error(f"Video file not found: {video_path}", device_id=self.device_id)
            return False

        # Switch account if needed
        if account_name and account_name != self.current_account:
            if not self.switch_account(account_name):
                return False

        self.is_uploading = True
        start_time = time.time()
        upload_id = None

        try:
            with PerformanceTracker(f"Upload {video_file.name}"):
                # Log upload start
                logger.log_upload_start(
                    self.device_id,
                    self.current_account or "unknown",
                    video_path
                )

                upload_id = self.db.log_upload(
                    device_id=self.device_id,
                    account_name=self.current_account or "unknown",
                    video_path=video_path,
                    caption=caption,
                    status="processing"
                )

                # Step 1: Push video to device
                logger.debug("Pushing video to device...", device_id=self.device_id)
                remote_path = f"/sdcard/DCIM/{video_file.name}"
                self.device.push_file(str(video_file), remote_path)

                # Step 2: Open TikTok
                logger.debug("Opening TikTok...", device_id=self.device_id)
                self.device.open_tiktok()

                # Step 3: Click "+" button to create new video
                logger.debug("Clicking + button...", device_id=self.device_id)
                self.device.tap(*self.coords["plus_button"])
                self.device.wait(2)

                # Step 4: Click "Upload" button
                logger.debug("Clicking upload button...", device_id=self.device_id)
                self.device.tap(*self.coords["upload_button"])
                self.device.wait(self.settings["delay_after_upload"])

                # Step 5: Select video from gallery
                logger.debug("Selecting video from gallery...", device_id=self.device_id)
                self.device.tap(*self.coords["gallery_first_video"])
                self.device.wait(2)

                # Step 6: Click "Next" button
                logger.debug("Clicking next button...", device_id=self.device_id)
                self.device.tap(*self.coords["next_button"])
                self.device.wait(self.settings["delay_video_load"])

                # Step 7: Add caption/description
                logger.debug(f"Adding caption: {caption}", device_id=self.device_id)
                self.device.tap(*self.coords["description_field"])
                self.device.wait(1)
                self.device.input_text(caption)
                self.device.wait(1)

                # Step 8: Set privacy to public (if needed)
                # Note: Customize based on your UI flow
                if self.settings["privacy"] == "public":
                    logger.debug("Setting privacy to public...", device_id=self.device_id)
                    # Implementation depends on TikTok UI version
                    # self.device.tap(*self.coords["privacy_button"])
                    # self.device.wait(1)
                    # self.device.tap(*self.coords["public_option"])
                    # self.device.wait(1)
                    pass

                # Step 9: Click "Post" button
                logger.debug("Clicking post button...", device_id=self.device_id)
                self.device.tap(*self.coords["post_button"])
                self.device.wait(self.settings["delay_processing"])

                # Step 10: Wait for upload to complete
                logger.debug("Waiting for upload to complete...", device_id=self.device_id)
                self.device.wait(5)

                # Step 11: Take screenshot if enabled
                if self.settings["enable_screenshots"]:
                    screenshot_path = (
                        config.LOGS_DIR /
                        f"screenshot_{self.device_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                    )
                    self.device.take_screenshot(str(screenshot_path))
                    logger.debug(f"Screenshot saved: {screenshot_path}", device_id=self.device_id)

                # Step 12: Clean up - delete video from device
                logger.debug("Cleaning up...", device_id=self.device_id)
                self.device.delete_file(remote_path)

                # Step 13: Go back to home
                self.device.tap(*self.coords["home_button"])
                self.device.wait(2)

                # Calculate duration
                duration = time.time() - start_time

                # Log success
                logger.log_upload_success(
                    self.device_id,
                    self.current_account or "unknown",
                    video_path,
                    duration
                )

                # Update database
                self.db.update_upload_status(upload_id, "success", upload_duration=duration)
                self.db.increment_device_stats(self.device_id, success=True)
                self.db.increment_account_stats(self.current_account, success=True)

                self.upload_count_today += 1
                self.is_uploading = False

                return True

        except Exception as e:
            duration = time.time() - start_time
            error_msg = str(e)

            logger.log_upload_failure(
                self.device_id,
                self.current_account or "unknown",
                video_path,
                error_msg
            )

            # Update database
            if upload_id:
                self.db.update_upload_status(
                    upload_id,
                    "failed",
                    error_message=error_msg,
                    upload_duration=duration
                )

            self.db.increment_device_stats(self.device_id, success=False)
            self.db.increment_account_stats(self.current_account, success=False)

            self.is_uploading = False
            return False

    # ═══════════════════════════════════════════════════════════════════════════
    # BATCH UPLOAD FROM CSV
    # ═══════════════════════════════════════════════════════════════════════════

    def process_upload_queue(self, account_name: str) -> Dict:
        """
        Process upload queue for a specific account

        CSV Format: video_path, caption
        """

        queue_file = config.get_upload_queue_path(account_name)

        if not queue_file.exists():
            logger.warning(
                f"Upload queue not found: {queue_file}",
                device_id=self.device_id,
                account=account_name
            )
            return {
                "total": 0,
                "successful": 0,
                "failed": 0,
                "errors": []
            }

        # Read CSV queue
        uploads = []
        with open(queue_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                uploads.append({
                    "video_path": row["video_path"],
                    "caption": row.get("caption", self.settings["default_caption"])
                })

        if not uploads:
            logger.info(
                f"No uploads in queue",
                device_id=self.device_id,
                account=account_name
            )
            return {
                "total": 0,
                "successful": 0,
                "failed": 0,
                "errors": []
            }

        # Process uploads
        logger.info(
            f"Processing {len(uploads)} uploads",
            device_id=self.device_id,
            account=account_name
        )

        results = {
            "total": len(uploads),
            "successful": 0,
            "failed": 0,
            "errors": []
        }

        for idx, upload_info in enumerate(uploads, 1):
            logger.info(
                f"Upload {idx}/{len(uploads)}: {Path(upload_info['video_path']).name}",
                device_id=self.device_id,
                account=account_name
            )

            success = self.upload_video(
                video_path=upload_info["video_path"],
                caption=upload_info["caption"],
                account_name=account_name
            )

            if success:
                results["successful"] += 1
            else:
                results["failed"] += 1
                results["errors"].append(upload_info["video_path"])

            # Add random delay between uploads
            if idx < len(uploads):
                delay = self.device.random_delay(
                    config.DEVICES[self.device_id]["upload_interval_min"],
                    config.DEVICES[self.device_id]["upload_interval_max"]
                )
                logger.debug(f"Waiting {delay:.0f}s before next upload...", device_id=self.device_id)

        # Clear queue file after processing
        queue_file.unlink()

        logger.info(
            f"Queue processing complete: {results['successful']}/{results['total']} successful",
            device_id=self.device_id,
            account=account_name
        )

        return results

    # ═══════════════════════════════════════════════════════════════════════════
    # UTILITY METHODS
    # ═══════════════════════════════════════════════════════════════════════════

    def get_status(self) -> Dict:
        """Get current uploader status"""
        return {
            "device_id": self.device_id,
            "current_account": self.current_account,
            "is_uploading": self.is_uploading,
            "upload_count_today": self.upload_count_today,
            "is_connected": self.device.is_connected
        }


# ═══════════════════════════════════════════════════════════════════════════════
# UPLOAD QUEUE GENERATOR (Helper)
# ═══════════════════════════════════════════════════════════════════════════════

def create_upload_queue(account_name: str, videos: List[Dict]) -> Path:
    """
    Create an upload queue CSV file for an account

    Args:
        account_name: Account name
        videos: List of dicts with 'video_path' and 'caption'

    Returns:
        Path to created CSV file
    """

    queue_file = config.get_upload_queue_path(account_name)

    with open(queue_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['video_path', 'caption'])
        writer.writeheader()

        for video in videos:
            writer.writerow({
                "video_path": video.get("video_path", ""),
                "caption": video.get("caption", config.UPLOAD_SETTINGS["default_caption"])
            })

    logger.info(f"Created upload queue for {account_name}: {len(videos)} videos")
    return queue_file


# ═══════════════════════════════════════════════════════════════════════════════
# USAGE EXAMPLE
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("🧪 Testing TikTok Uploader...\n")

    # This is just a demonstration - actual usage is in main.py

    # Example: Create upload queue
    test_videos = [
        {
            "video_path": "/path/to/video1.mp4",
            "caption": "Amazing content! 🔥 #fyp #viral"
        },
        {
            "video_path": "/path/to/video2.mp4",
            "caption": "Check this out! ✨ #trending"
        },
    ]

    queue_file = create_upload_queue("account1", test_videos)
    print(f"✅ Created upload queue: {queue_file}")

    print("\n📝 Queue CSV format:")
    print("   video_path,caption")
    print("   /path/to/video.mp4,My awesome caption #fyp")

    print("\n✅ Uploader test completed!")
    print("\n💡 To use the uploader:")
    print("   1. Create upload queue CSV files")
    print("   2. Run main.py to start automation")
    print("   3. Monitor via web dashboard at http://localhost:5000")
