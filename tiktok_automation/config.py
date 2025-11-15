"""
TikTok Automation System - Master Configuration
Supports 10+ devices, 100+ accounts, 400+ daily uploads
"""

import os
from pathlib import Path

# ════════════════════════════════════════════════════════════════════════════════
# BASE PATHS
# ════════════════════════════════════════════════════════════════════════════════

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"
VIDEOS_DIR = BASE_DIR / "videos"
DATABASE_PATH = DATA_DIR / "tiktok_automation.db"

# Create directories if they don't exist
for directory in [DATA_DIR, LOGS_DIR, VIDEOS_DIR]:
    directory.mkdir(exist_ok=True)

# ════════════════════════════════════════════════════════════════════════════════
# DEVICE CONFIGURATION (10 Devices)
# ════════════════════════════════════════════════════════════════════════════════

DEVICES = {
    "device1": {
        "name": "Samsung A15 #1",
        "serial": "R58N60XXXXXX",  # Replace with actual device serial
        "model": "Samsung A15",
        "max_accounts": 10,
        "daily_uploads_per_account": 4,
        "icon": "📱",
        "status": "active"
    },
    "device2": {
        "name": "Samsung A15 #2",
        "serial": "R58N60YYYYYY",
        "model": "Samsung A15",
        "max_accounts": 10,
        "daily_uploads_per_account": 4,
        "icon": "📱",
        "status": "active"
    },
    "device3": {
        "name": "Samsung A15 #3",
        "serial": "R58N60ZZZZZZ",
        "model": "Samsung A15",
        "max_accounts": 10,
        "daily_uploads_per_account": 4,
        "icon": "📱",
        "status": "active"
    },
    "device4": {
        "name": "Samsung A15 #4",
        "serial": "R58N60AAAAAA",
        "model": "Samsung A15",
        "max_accounts": 10,
        "daily_uploads_per_account": 4,
        "icon": "📱",
        "status": "active"
    },
    "device5": {
        "name": "Samsung A15 #5",
        "serial": "R58N60BBBBBB",
        "model": "Samsung A15",
        "max_accounts": 10,
        "daily_uploads_per_account": 4,
        "icon": "📱",
        "status": "active"
    },
    "device6": {
        "name": "Samsung A15 #6",
        "serial": "R58N60CCCCCC",
        "model": "Samsung A15",
        "max_accounts": 10,
        "daily_uploads_per_account": 4,
        "icon": "📱",
        "status": "active"
    },
    "device7": {
        "name": "Samsung A15 #7",
        "serial": "R58N60DDDDDD",
        "model": "Samsung A15",
        "max_accounts": 10,
        "daily_uploads_per_account": 4,
        "icon": "📱",
        "status": "active"
    },
    "device8": {
        "name": "Samsung A15 #8",
        "serial": "R58N60EEEEEE",
        "model": "Samsung A15",
        "max_accounts": 10,
        "daily_uploads_per_account": 4,
        "icon": "📱",
        "status": "active"
    },
    "device9": {
        "name": "Samsung A15 #9",
        "serial": "R58N60FFFFFF",
        "model": "Samsung A15",
        "max_accounts": 10,
        "daily_uploads_per_account": 4,
        "icon": "📱",
        "status": "active"
    },
    "device10": {
        "name": "Samsung A15 #10",
        "serial": "R58N60GGGGGG",
        "model": "Samsung A15",
        "max_accounts": 10,
        "daily_uploads_per_account": 4,
        "icon": "📱",
        "status": "active"
    }
}

# ════════════════════════════════════════════════════════════════════════════════
# ACCOUNT CONFIGURATION (100 Accounts distributed across 10 devices)
# ════════════════════════════════════════════════════════════════════════════════

def generate_accounts(num_accounts=100, num_devices=10):
    """Generate account configuration distributed across devices"""
    accounts = {}
    accounts_per_device = num_accounts // num_devices

    for i in range(1, num_accounts + 1):
        device_num = ((i - 1) // accounts_per_device) + 1
        if device_num > num_devices:
            device_num = num_devices

        account_id = f"account{i}"
        accounts[account_id] = {
            "username": f"user_{i:03d}",
            "device": f"device{device_num}",
            "daily_limit": 4,
            "status": "active",
            "total_uploads": 0,
            "today_uploads": 0,
            "success_rate": 100.0,
            "last_upload": None
        }

    return accounts

ACCOUNTS = generate_accounts(100, 10)

# ════════════════════════════════════════════════════════════════════════════════
# UI COORDINATES FOR TIKTOK APP (Samsung A15 - 1080x2340 resolution)
# ════════════════════════════════════════════════════════════════════════════════

COORDINATES = {
    # Upload flow
    "upload_button": (540, 2200),           # Bottom center "+" button
    "upload_option": (540, 1800),           # "Upload" option
    "select_video": (270, 600),             # First video in gallery
    "next_button": (950, 150),              # Top right "Next"

    # Video editing
    "caption_field": (540, 800),            # Caption text field
    "hashtag_position": (540, 850),         # Hashtag input area
    "post_button": (950, 150),              # Top right "Post"

    # Account switching
    "profile_tab": (950, 2200),             # Bottom right profile
    "menu_button": (950, 150),              # Top right menu
    "switch_account": (540, 1000),          # Switch account option
    "account_list_start": (540, 600),       # First account in list
    "account_spacing": 200,                 # Space between accounts

    # Navigation
    "home_tab": (130, 2200),                # Bottom left home
    "back_button": (100, 150),              # Top left back

    # Confirmation
    "confirm_yes": (640, 1300),             # Confirm dialog "Yes"
    "confirm_no": (440, 1300),              # Confirm dialog "No"
}

# ════════════════════════════════════════════════════════════════════════════════
# TIMING CONFIGURATION (milliseconds)
# ════════════════════════════════════════════════════════════════════════════════

TIMINGS = {
    "tap_delay": 500,                       # Delay after each tap
    "screen_load": 2000,                    # Wait for screen to load
    "video_upload": 10000,                  # Wait for video upload
    "video_processing": 15000,              # Wait for video processing
    "account_switch": 3000,                 # Wait for account switch
    "app_launch": 5000,                     # Wait for app to launch
    "retry_delay": 5000,                    # Delay before retry
    "between_uploads": 300000,              # 5 minutes between uploads (300000ms)
    "safety_delay_min": 60000,              # Minimum 1 minute safety delay
    "safety_delay_max": 180000,             # Maximum 3 minutes safety delay
}

# ════════════════════════════════════════════════════════════════════════════════
# UPLOAD CONFIGURATION
# ════════════════════════════════════════════════════════════════════════════════

UPLOAD_CONFIG = {
    "max_retries": 3,
    "retry_on_failure": True,
    "verify_upload": True,
    "screenshot_on_error": True,
    "cleanup_after_upload": False,
    "randomize_timing": True,              # Add random delays for more human-like behavior
    "timing_variance": 0.2,                # ±20% variance in timings
}

# ════════════════════════════════════════════════════════════════════════════════
# TIKTOK APP CONFIGURATION
# ════════════════════════════════════════════════════════════════════════════════

TIKTOK_CONFIG = {
    "package_name": "com.zhiliaoapp.musically",
    "activity_name": ".MainActivity",
    "video_path_on_device": "/sdcard/DCIM/TikTok/",
    "max_video_size_mb": 287,              # TikTok limit is 287MB
    "supported_formats": [".mp4", ".mov", ".avi"],
    "min_video_duration": 1,               # seconds
    "max_video_duration": 600,             # 10 minutes
}

# ════════════════════════════════════════════════════════════════════════════════
# HASHTAG POOLS (Rotate through these)
# ════════════════════════════════════════════════════════════════════════════════

HASHTAG_POOLS = {
    "general": [
        "#fyp #foryou #viral #trending",
        "#foryoupage #fyp #trending #viral",
        "#viral #foryou #trend #fyp",
        "#trending #foryoupage #viral #foryou",
    ],
    "business": [
        "#business #entrepreneur #success #motivation",
        "#marketing #businesstips #success #entrepreneur",
        "#entrepreneurship #business #hustle #success",
    ],
    "comedy": [
        "#funny #comedy #laugh #humor",
        "#lol #funnyvideos #comedy #memes",
        "#humor #funnytiktok #laughs #comedy",
    ],
    "lifestyle": [
        "#lifestyle #life #daily #vlog",
        "#dailyvlog #lifestyle #vibes #life",
        "#lifestvle #mood #aesthetic #vibes",
    ]
}

# ════════════════════════════════════════════════════════════════════════════════
# CAPTION TEMPLATES
# ════════════════════════════════════════════════════════════════════════════════

CAPTION_TEMPLATES = [
    "Check this out! 🔥",
    "You need to see this! 👀",
    "This is amazing! ✨",
    "Don't miss this! 💯",
    "Incredible! 🌟",
    "Must watch! 👇",
    "This changed everything! 💪",
    "Game changer! 🚀",
]

# ════════════════════════════════════════════════════════════════════════════════
# DASHBOARD CONFIGURATION
# ════════════════════════════════════════════════════════════════════════════════

DASHBOARD_CONFIG = {
    "host": "0.0.0.0",
    "port": 5000,
    "debug": True,
    "secret_key": "tiktok-automation-secret-key-change-in-production",
    "websocket_enabled": True,
    "update_interval": 1000,               # Update frontend every 1 second
    "chart_data_points": 30,               # Show last 30 data points in charts
}

# ════════════════════════════════════════════════════════════════════════════════
# LOGGING CONFIGURATION
# ════════════════════════════════════════════════════════════════════════════════

LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "date_format": "%Y-%m-%d %H:%M:%S",
    "log_to_file": True,
    "log_to_console": True,
    "max_log_size_mb": 10,
    "backup_count": 5,
}

# ════════════════════════════════════════════════════════════════════════════════
# ERROR HANDLING
# ════════════════════════════════════════════════════════════════════════════════

ERROR_ACTIONS = {
    "device_not_found": "skip",            # skip, retry, stop
    "account_banned": "skip",
    "upload_failed": "retry",
    "network_error": "retry",
    "app_crash": "restart",
    "unknown_error": "screenshot_and_skip",
}

# ════════════════════════════════════════════════════════════════════════════════
# PERFORMANCE MONITORING
# ════════════════════════════════════════════════════════════════════════════════

MONITORING = {
    "track_upload_time": True,
    "track_success_rate": True,
    "track_device_performance": True,
    "alert_on_failure_rate": 0.1,          # Alert if failure rate > 10%
    "alert_on_slow_upload": 60,            # Alert if upload takes > 60 seconds
}

# ════════════════════════════════════════════════════════════════════════════════
# EXPORT SETTINGS
# ════════════════════════════════════════════════════════════════════════════════

EXPORT_CONFIG = {
    "formats": ["csv", "json", "xlsx"],
    "include_charts": True,
    "include_logs": True,
    "compress_export": True,
}
