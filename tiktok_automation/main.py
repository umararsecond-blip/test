"""
TikTok Automation System - Main Entry Point
===========================================

This is the main script to run TikTok upload automation.

Usage:
    python main.py                  # Process upload_queue.csv
    python main.py --test           # Run in test mode
    python main.py --csv custom.csv # Use custom CSV file
"""

import argparse
import sys
import os
import time
from typing import List, Dict, Tuple
import pandas as pd
from collections import defaultdict

from config import (
    DEVICES,
    UPLOAD_QUEUE_CSV,
    VIDEOS_FOLDER,
    VALIDATE_CSV,
    CHECK_DUPLICATES,
    DUPLICATE_TRACKING_FILE,
    MAX_UPLOADS_PER_ACCOUNT_PER_DAY,
    MAX_TOTAL_UPLOADS_PER_SESSION,
    CONTINUE_ON_ERROR
)
from device_controller import get_connected_devices, is_adb_installed
from logger import UploadLogger, quick_log_info, quick_log_error, quick_log_success, quick_log_warning
from tiktok_uploader import TikTokUploader
import json
from datetime import datetime, timedelta


def check_prerequisites() -> bool:
    """
    Check if all prerequisites are met before starting.

    Returns:
        True if all checks pass, False otherwise
    """
    quick_log_info("Checking prerequisites...")

    # Check if ADB is installed
    if not is_adb_installed():
        quick_log_error("ADB is not installed or not in PATH")
        quick_log_error("Please install Android SDK Platform Tools")
        quick_log_error("Download: https://developer.android.com/studio/releases/platform-tools")
        return False

    quick_log_success("ADB is installed")

    # Check if devices are connected
    connected = get_connected_devices()

    if not connected:
        quick_log_error("No Android devices connected")
        quick_log_error("Please connect devices via USB and enable USB debugging")
        return False

    quick_log_success(f"Found {len(connected)} connected device(s)")
    for device_id, status in connected:
        quick_log_info(f"  - {device_id} ({status})")

    # Check if videos folder exists
    if not os.path.exists(VIDEOS_FOLDER):
        quick_log_warning(f"Videos folder not found: {VIDEOS_FOLDER}")
        os.makedirs(VIDEOS_FOLDER, exist_ok=True)
        quick_log_info(f"Created videos folder: {VIDEOS_FOLDER}")

    return True


def load_upload_queue(csv_path: str) -> Tuple[bool, pd.DataFrame]:
    """
    Load and validate upload queue from CSV.

    Args:
        csv_path: Path to CSV file

    Returns:
        Tuple of (success: bool, dataframe: pd.DataFrame)
    """
    quick_log_info(f"Loading upload queue from: {csv_path}")

    # Check if file exists
    if not os.path.exists(csv_path):
        quick_log_error(f"CSV file not found: {csv_path}")
        return False, pd.DataFrame()

    try:
        # Load CSV
        df = pd.read_csv(csv_path)

        # Validate required columns
        required_columns = ['video_file', 'caption', 'hashtags', 'account']
        missing_columns = [col for col in required_columns if col not in df.columns]

        if missing_columns:
            quick_log_error(f"CSV is missing required columns: {', '.join(missing_columns)}")
            return False, pd.DataFrame()

        # Check if empty
        if len(df) == 0:
            quick_log_error("CSV file is empty")
            return False, pd.DataFrame()

        quick_log_success(f"Loaded {len(df)} upload(s) from queue")

        # Validate each row if configured
        if VALIDATE_CSV:
            valid_rows = []
            for idx, row in df.iterrows():
                video_file = row['video_file']
                video_path = os.path.join(VIDEOS_FOLDER, video_file)

                # Check if video file exists
                if not os.path.exists(video_path):
                    quick_log_warning(f"Row {idx + 1}: Video file not found: {video_file}")
                    continue

                # Check if account is valid
                account = row['account']
                account_found = False
                for device_config in DEVICES.values():
                    if account in device_config['accounts']:
                        account_found = True
                        break

                if not account_found:
                    quick_log_warning(f"Row {idx + 1}: Unknown account: {account}")
                    continue

                valid_rows.append(row)

            if not valid_rows:
                quick_log_error("No valid uploads found in CSV")
                return False, pd.DataFrame()

            df = pd.DataFrame(valid_rows).reset_index(drop=True)
            quick_log_info(f"Validated {len(df)} upload(s)")

        return True, df

    except Exception as e:
        quick_log_error(f"Failed to load CSV: {str(e)}")
        return False, pd.DataFrame()


def check_duplicate_tracking(video_file: str, account: str) -> bool:
    """
    Check if video has already been uploaded to this account.

    Args:
        video_file: Video filename
        account: Account name

    Returns:
        True if duplicate found, False otherwise
    """
    if not CHECK_DUPLICATES:
        return False

    if not os.path.exists(DUPLICATE_TRACKING_FILE):
        return False

    try:
        with open(DUPLICATE_TRACKING_FILE, 'r') as f:
            history = json.load(f)

        key = f"{account}:{video_file}"
        return key in history

    except:
        return False


def track_upload(video_file: str, account: str):
    """
    Track uploaded video to prevent duplicates.

    Args:
        video_file: Video filename
        account: Account name
    """
    if not CHECK_DUPLICATES:
        return

    try:
        # Load existing history
        history = {}
        if os.path.exists(DUPLICATE_TRACKING_FILE):
            with open(DUPLICATE_TRACKING_FILE, 'r') as f:
                history = json.load(f)

        # Add new entry
        key = f"{account}:{video_file}"
        history[key] = datetime.now().isoformat()

        # Save updated history
        os.makedirs(os.path.dirname(DUPLICATE_TRACKING_FILE), exist_ok=True)
        with open(DUPLICATE_TRACKING_FILE, 'w') as f:
            json.dump(history, f, indent=2)

    except Exception as e:
        quick_log_warning(f"Failed to track upload: {str(e)}")


def distribute_uploads(df: pd.DataFrame) -> Dict[str, List[Dict]]:
    """
    Distribute uploads across devices based on accounts.

    Args:
        df: DataFrame with upload queue

    Returns:
        Dictionary mapping device_key to list of upload tasks
    """
    # Create device-to-upload mapping
    device_uploads = defaultdict(list)

    # Map each account to its device
    account_to_device = {}
    for device_key, device_config in DEVICES.items():
        for account in device_config['accounts']:
            account_to_device[account] = device_key

    # Distribute uploads
    for _, row in df.iterrows():
        account = row['account']

        if account not in account_to_device:
            quick_log_warning(f"Account {account} not found in any device configuration")
            continue

        device_key = account_to_device[account]

        upload_task = {
            'video_file': row['video_file'],
            'caption': row['caption'],
            'hashtags': row['hashtags'],
            'account': account
        }

        device_uploads[device_key].append(upload_task)

    return dict(device_uploads)


def process_device_uploads(
    device_key: str,
    device_config: Dict,
    uploads: List[Dict],
    logger: UploadLogger
) -> int:
    """
    Process uploads for a specific device.

    Args:
        device_key: Device key (e.g., 'device1')
        device_config: Device configuration from config.py
        uploads: List of upload tasks
        logger: Logger instance

    Returns:
        Number of successful uploads
    """
    device_name = device_config['name']
    device_id = device_config['adb_id']

    logger.info(f"\n{'=' * 70}")
    logger.info(f"Processing {len(uploads)} upload(s) for {device_name}")
    logger.info(f"{'=' * 70}\n")

    # Initialize uploader
    try:
        uploader = TikTokUploader(device_id, device_key, device_name, logger)
    except Exception as e:
        logger.error(f"Failed to initialize uploader for {device_name}: {str(e)}")
        return 0

    # Track uploads per account (for daily limits)
    account_upload_counts = defaultdict(int)

    # Process each upload
    successful_uploads = 0

    for idx, upload in enumerate(uploads, 1):
        video_file = upload['video_file']
        caption = upload['caption']
        hashtags = upload['hashtags']
        account = upload['account']

        logger.print_progress(idx, len(uploads), device_name)

        # Check daily limit for this account
        if account_upload_counts[account] >= MAX_UPLOADS_PER_ACCOUNT_PER_DAY:
            logger.warning(f"Daily upload limit reached for {account} ({MAX_UPLOADS_PER_ACCOUNT_PER_DAY})")
            logger.warning(f"Skipping: {video_file}")
            continue

        # Check for duplicates
        if check_duplicate_tracking(video_file, account):
            logger.warning(f"Duplicate upload detected: {video_file} to {account}")
            logger.warning("Skipping (already uploaded)")
            continue

        # Build full video path
        video_path = os.path.join(VIDEOS_FOLDER, video_file)

        # Attempt upload
        success = uploader.upload_video(video_path, caption, hashtags, account)

        if success:
            successful_uploads += 1
            account_upload_counts[account] += 1

            # Track upload to prevent duplicates
            track_upload(video_file, account)

            logger.success(f"Progress: {successful_uploads}/{len(uploads)} successful")
        else:
            logger.error(f"Upload failed: {video_file}")

            # Check if we should continue
            if not CONTINUE_ON_ERROR:
                logger.error("Stopping due to error (CONTINUE_ON_ERROR is False)")
                break

        # Add delay between uploads
        if idx < len(uploads):
            logger.debug("Waiting before next upload...")
            time.sleep(5)

    # Cleanup
    uploader.cleanup()

    # Print device statistics
    stats = uploader.get_statistics()
    logger.info(f"\n{device_name} Statistics:")
    logger.info(f"  Total: {stats['total_uploads']}")
    logger.info(f"  Successful: {stats['successful']}")
    logger.info(f"  Failed: {stats['failed']}")
    logger.info(f"  Success Rate: {stats['success_rate']:.1f}%")

    return successful_uploads


def run_automation(csv_path: str):
    """
    Main automation workflow.

    Args:
        csv_path: Path to CSV file with upload queue
    """
    # Initialize logger
    logger = UploadLogger()

    try:
        # Load upload queue
        success, df = load_upload_queue(csv_path)
        if not success:
            return

        # Check session limit
        total_uploads = len(df)
        if total_uploads > MAX_TOTAL_UPLOADS_PER_SESSION:
            logger.warning(f"Upload queue ({total_uploads}) exceeds session limit ({MAX_TOTAL_UPLOADS_PER_SESSION})")
            logger.warning(f"Only processing first {MAX_TOTAL_UPLOADS_PER_SESSION} uploads")
            df = df.head(MAX_TOTAL_UPLOADS_PER_SESSION)

        # Distribute uploads across devices
        device_uploads = distribute_uploads(df)

        if not device_uploads:
            logger.error("No uploads to process after distribution")
            return

        # Show distribution summary
        logger.info("\nUpload Distribution:")
        for device_key, uploads in device_uploads.items():
            device_name = DEVICES[device_key]['name']
            logger.info(f"  {device_name}: {len(uploads)} upload(s)")

        # Confirm start
        logger.info("\n" + "=" * 70)
        logger.info(f"Ready to process {len(df)} upload(s) across {len(device_uploads)} device(s)")
        logger.info("=" * 70)
        logger.info("Press ENTER to start, or Ctrl+C to cancel...")

        try:
            input()
        except KeyboardInterrupt:
            logger.warning("\nAutomation cancelled by user")
            return

        # Process uploads for each device
        total_successful = 0

        for device_key, uploads in device_uploads.items():
            if device_key not in DEVICES:
                logger.warning(f"Device {device_key} not found in configuration")
                continue

            device_config = DEVICES[device_key]

            # Process uploads for this device
            successful = process_device_uploads(device_key, device_config, uploads, logger)
            total_successful += successful

        # Print final summary
        logger.info("\n" + "=" * 70)
        logger.info("AUTOMATION COMPLETE")
        logger.info("=" * 70)
        logger.info(f"Total Successful Uploads: {total_successful}/{len(df)}")

    except KeyboardInterrupt:
        logger.warning("\nAutomation interrupted by user")

    except Exception as e:
        logger.error(f"Automation error: {str(e)}")
        import traceback
        logger.debug(traceback.format_exc())

    finally:
        # Close logger and print statistics
        logger.close()


def create_test_csv():
    """Create a test CSV file with sample data."""
    test_csv = os.path.join(os.path.dirname(UPLOAD_QUEUE_CSV), 'test_upload_queue.csv')

    data = {
        'video_file': ['test_video1.mp4', 'test_video2.mp4'],
        'caption': ['Test caption 1', 'Test caption 2'],
        'hashtags': ['#test #automation', '#python #tiktok'],
        'account': ['account1', 'account1']
    }

    df = pd.DataFrame(data)
    df.to_csv(test_csv, index=False)

    quick_log_success(f"Created test CSV: {test_csv}")
    return test_csv


def main():
    """Main entry point."""
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description='TikTok Upload Automation System',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                    Process default upload queue
  python main.py --test             Run in test mode
  python main.py --csv custom.csv   Use custom CSV file

For more information, see README.md
        """
    )

    parser.add_argument(
        '--csv',
        type=str,
        default=UPLOAD_QUEUE_CSV,
        help='Path to CSV file with upload queue'
    )

    parser.add_argument(
        '--test',
        action='store_true',
        help='Run in test mode (creates sample CSV)'
    )

    args = parser.parse_args()

    # Print banner
    print("\n" + "=" * 70)
    print(" " * 15 + "TikTok Upload Automation System")
    print("=" * 70 + "\n")

    # Check prerequisites
    if not check_prerequisites():
        quick_log_error("Prerequisites check failed")
        quick_log_error("Please fix the issues above and try again")
        sys.exit(1)

    # Test mode
    if args.test:
        quick_log_info("Running in TEST mode")
        csv_path = create_test_csv()
    else:
        csv_path = args.csv

    # Run automation
    run_automation(csv_path)


if __name__ == '__main__':
    main()
