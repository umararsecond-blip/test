"""
TikTok Automation System - Configuration File
==============================================

This file contains ALL configuration settings for the TikTok automation system.
Modify these settings according to your needs.

IMPORTANT: Before running the automation, you MUST configure the coordinates
for each device using the coordinate_finder.py tool!
"""

import os

# =============================================================================
# DEVICE CONFIGURATION
# =============================================================================

# Define all Android devices connected via USB
# Each device has a unique ADB device ID and manages multiple TikTok accounts
# To find device IDs, run: adb devices
DEVICES = {
    "device1": {
        "name": "Samsung Galaxy A15",
        "adb_id": "SAMSUNG_A15_ID",  # Replace with actual device ID from 'adb devices'
        "resolution": (1080, 2340),
        "accounts": [
            "account1",
            "account2",
            "account3",
            "account4",
            "account5",
            "account6",
            "account7",
            "account8"
        ]
    },
    "device2": {
        "name": "Redmi 10C",
        "adb_id": "REDMI_10C_ID",  # Replace with actual device ID from 'adb devices'
        "resolution": (720, 1650),
        "accounts": [
            "account9",
            "account10",
            "account11",
            "account12",
            "account13",
            "account14",
            "account15",
            "account16"
        ]
    },
    "device3": {
        "name": "Vivo 2029",
        "adb_id": "VIVO_2029_ID",  # Replace with actual device ID from 'adb devices'
        "resolution": (720, 1612),
        "accounts": [
            "account17",
            "account18",
            "account19",
            "account20",
            "account21",
            "account22",
            "account23",
            "account24"
        ]
    }
}

# =============================================================================
# TIKTOK APP COORDINATES
# =============================================================================

# Screen tap coordinates for each device
# These coordinates are CRITICAL - use coordinate_finder.py to find them!
# Format: (x, y) where x is horizontal position, y is vertical position

TIKTOK_COORDS = {
    "device1": {  # Samsung Galaxy A15 (1080x2340)
        # Bottom navigation bar
        "home_plus_button": (540, 2200),        # The big + button at bottom center

        # Upload flow buttons
        "upload_button": (540, 1800),            # "Upload" option after tapping +
        "select_video": (180, 400),              # First video in gallery (top-left)
        "next_button": (970, 100),               # "Next" button (top-right)
        "caption_field": (540, 800),             # Caption text input field
        "post_button": (900, 100),               # "Post" button (top-right)
        "drafts_button": (180, 100),             # "Drafts" button (top-left)
        "back_button": (50, 100),                # Back arrow (top-left)

        # Account switching UI elements
        "profile_icon": (970, 2200),             # Profile icon (bottom-right)
        "menu_icon": (970, 100),                 # Three dots menu (top-right)
        "switch_account_button": (540, 1200),    # "Switch account" in menu

        # Account slots (when switching accounts)
        "account_slot_account1": (540, 400),
        "account_slot_account2": (540, 600),
        "account_slot_account3": (540, 800),
        "account_slot_account4": (540, 1000),
        "account_slot_account5": (540, 1200),
        "account_slot_account6": (540, 1400),
        "account_slot_account7": (540, 1600),
        "account_slot_account8": (540, 1800),
    },

    "device2": {  # Redmi 10C (720x1650)
        # Bottom navigation bar
        "home_plus_button": (360, 1550),

        # Upload flow buttons
        "upload_button": (360, 1200),
        "select_video": (120, 300),
        "next_button": (650, 80),
        "caption_field": (360, 600),
        "post_button": (600, 80),
        "drafts_button": (120, 80),
        "back_button": (40, 80),

        # Account switching UI elements
        "profile_icon": (650, 1550),
        "menu_icon": (650, 80),
        "switch_account_button": (360, 900),

        # Account slots
        "account_slot_account9": (360, 300),
        "account_slot_account10": (360, 450),
        "account_slot_account11": (360, 600),
        "account_slot_account12": (360, 750),
        "account_slot_account13": (360, 900),
        "account_slot_account14": (360, 1050),
        "account_slot_account15": (360, 1200),
        "account_slot_account16": (360, 1350),
    },

    "device3": {  # Vivo 2029 (720x1612)
        # Bottom navigation bar
        "home_plus_button": (360, 1510),

        # Upload flow buttons
        "upload_button": (360, 1150),
        "select_video": (120, 290),
        "next_button": (650, 75),
        "caption_field": (360, 580),
        "post_button": (600, 75),
        "drafts_button": (120, 75),
        "back_button": (40, 75),

        # Account switching UI elements
        "profile_icon": (650, 1510),
        "menu_icon": (650, 75),
        "switch_account_button": (360, 870),

        # Account slots
        "account_slot_account17": (360, 290),
        "account_slot_account18": (360, 435),
        "account_slot_account19": (360, 580),
        "account_slot_account20": (360, 725),
        "account_slot_account21": (360, 870),
        "account_slot_account22": (360, 1015),
        "account_slot_account23": (360, 1160),
        "account_slot_account24": (360, 1305),
    }
}

# =============================================================================
# TIKTOK APP SETTINGS
# =============================================================================

# TikTok app package name (used to launch the app)
TIKTOK_PACKAGE = "com.zhiliaoapp.musically"  # Standard TikTok package name

# Alternative package name for TikTok Lite (uncomment if using TikTok Lite)
# TIKTOK_PACKAGE = "com.zhiliaoapp.musically.go"

# =============================================================================
# UPLOAD BEHAVIOR SETTINGS
# =============================================================================

# Posting mode: 'draft' or 'post'
# - 'draft': Save videos as drafts (safer, allows manual review before posting)
# - 'post': Post videos immediately (faster, but no review)
POSTING_MODE = 'draft'

# Account switching mode: 'manual' or 'auto'
# - 'manual': Script pauses and waits for you to manually switch accounts
#   (more reliable, recommended for beginners)
# - 'auto': Script attempts to switch accounts automatically via taps
#   (experimental, may need coordinate adjustments)
ACCOUNT_SWITCHING_MODE = 'manual'

# =============================================================================
# FILE PATHS
# =============================================================================

# Base directory (project root)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Folder containing videos to upload
VIDEOS_FOLDER = os.path.join(BASE_DIR, "videos")

# CSV file with upload queue
UPLOAD_QUEUE_CSV = os.path.join(BASE_DIR, "data", "upload_queue.csv")

# Logs directory
LOGS_DIR = os.path.join(BASE_DIR, "logs")

# Device storage path where videos are temporarily stored
# This is the path ON THE ANDROID DEVICE
DEVICE_VIDEO_PATH = "/sdcard/TikTok_Automation/"

# =============================================================================
# TIMING AND DELAY SETTINGS
# =============================================================================

# These delays make the automation appear more human-like
# All delays are in seconds

# Delay range after tapping buttons (randomized between min and max)
TAP_DELAY_MIN = 2.0
TAP_DELAY_MAX = 4.0

# Delay range after typing text
TYPE_DELAY_MIN = 1.5
TYPE_DELAY_MAX = 3.0

# Delay after app launches (wait for app to fully load)
APP_LAUNCH_DELAY = 5.0

# Delay after video transfer (wait for file to be accessible)
FILE_TRANSFER_DELAY = 2.0

# Delay when waiting for screen changes or animations
SCREEN_CHANGE_DELAY = 3.0

# Delay when switching accounts manually (time for user to switch)
MANUAL_SWITCH_PROMPT_DELAY = 1.0

# Maximum time to wait for user input during manual account switching (seconds)
MANUAL_SWITCH_TIMEOUT = 300  # 5 minutes

# =============================================================================
# RETRY AND ERROR HANDLING
# =============================================================================

# Maximum number of retry attempts for failed uploads
MAX_RETRY_ATTEMPTS = 3

# Delay between retry attempts (seconds)
RETRY_DELAY = 10.0

# Whether to continue processing queue if one upload fails
CONTINUE_ON_ERROR = True

# Whether to take screenshots on errors (helpful for debugging)
SCREENSHOT_ON_ERROR = True

# =============================================================================
# LOGGING SETTINGS
# =============================================================================

# Log file name format (uses timestamp)
LOG_FILE_FORMAT = "tiktok_upload_%Y%m%d_%H%M%S.log"

# Console logging level: 'DEBUG', 'INFO', 'WARNING', 'ERROR'
CONSOLE_LOG_LEVEL = 'INFO'

# File logging level: 'DEBUG', 'INFO', 'WARNING', 'ERROR'
FILE_LOG_LEVEL = 'DEBUG'

# Maximum log file size (bytes) before rotation
MAX_LOG_SIZE = 10 * 1024 * 1024  # 10 MB

# Number of backup log files to keep
LOG_BACKUP_COUNT = 5

# =============================================================================
# ADVANCED SETTINGS
# =============================================================================

# ADB command timeout (seconds)
ADB_COMMAND_TIMEOUT = 30

# Whether to validate CSV before processing
VALIDATE_CSV = True

# Whether to check for duplicate uploads
CHECK_DUPLICATES = True

# Duplicate tracking file
DUPLICATE_TRACKING_FILE = os.path.join(BASE_DIR, "data", "upload_history.json")

# Whether to wake and unlock devices before starting
AUTO_WAKE_UNLOCK = True

# Swipe distance for scrolling (pixels)
SCROLL_DISTANCE = 500

# Swipe duration (milliseconds)
SWIPE_DURATION = 300

# =============================================================================
# SAFETY LIMITS
# =============================================================================

# Maximum number of uploads per account per day (to avoid TikTok limits)
MAX_UPLOADS_PER_ACCOUNT_PER_DAY = 5

# Maximum total uploads per session
MAX_TOTAL_UPLOADS_PER_SESSION = 50

# Cooldown period between uploads on same account (seconds)
ACCOUNT_COOLDOWN = 600  # 10 minutes

# =============================================================================
# COORDINATE FINDER SETTINGS
# =============================================================================

# How long to wait for taps when finding coordinates (seconds)
COORDINATE_FINDER_TIMEOUT = 60

# Whether to show visual feedback when testing coordinates
SHOW_TAP_FEEDBACK = True

# =============================================================================
# END OF CONFIGURATION
# =============================================================================

# Create necessary directories if they don't exist
os.makedirs(VIDEOS_FOLDER, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)
os.makedirs(os.path.dirname(UPLOAD_QUEUE_CSV), exist_ok=True)
