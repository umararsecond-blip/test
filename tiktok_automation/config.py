"""
TikTok Automation - Master Configuration
Supports 10+ devices and 100+ accounts with scalable architecture
"""

import os
from pathlib import Path

# ═══════════════════════════════════════════════════════════════════════════════
# PATH CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

BASE_DIR = Path(__file__).parent
UPLOAD_QUEUES_DIR = BASE_DIR / "upload_queues"
LOGS_DIR = BASE_DIR / "logs"
VIDEOS_DIR = BASE_DIR / "videos"
DATABASE_PATH = BASE_DIR / "tiktok_automation.db"

# Create directories if they don't exist
for directory in [UPLOAD_QUEUES_DIR, LOGS_DIR, VIDEOS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# ═══════════════════════════════════════════════════════════════════════════════
# DEVICE CONFIGURATION - 10 Devices
# ═══════════════════════════════════════════════════════════════════════════════

DEVICES = {
    "device1": {
        "name": "Samsung A15 #1",
        "serial": "RF8W504EZNA",  # Replace with actual device serial
        "model": "Samsung A15",
        "accounts": ["account1", "account2", "account3", "account4", "account5",
                     "account6", "account7", "account8", "account9", "account10"],
        "max_uploads_per_day": 40,
        "upload_interval_min": 300,  # 5 minutes between uploads
        "upload_interval_max": 900,  # 15 minutes max
    },
    "device2": {
        "name": "Samsung A15 #2",
        "serial": "RF8W504EZNB",
        "model": "Samsung A15",
        "accounts": ["account11", "account12", "account13", "account14", "account15",
                     "account16", "account17", "account18", "account19", "account20"],
        "max_uploads_per_day": 40,
        "upload_interval_min": 300,
        "upload_interval_max": 900,
    },
    "device3": {
        "name": "Samsung A15 #3",
        "serial": "RF8W504EZNC",
        "model": "Samsung A15",
        "accounts": ["account21", "account22", "account23", "account24", "account25",
                     "account26", "account27", "account28", "account29", "account30"],
        "max_uploads_per_day": 40,
        "upload_interval_min": 300,
        "upload_interval_max": 900,
    },
    "device4": {
        "name": "Samsung A15 #4",
        "serial": "RF8W504EZND",
        "model": "Samsung A15",
        "accounts": ["account31", "account32", "account33", "account34", "account35",
                     "account36", "account37", "account38", "account39", "account40"],
        "max_uploads_per_day": 40,
        "upload_interval_min": 300,
        "upload_interval_max": 900,
    },
    "device5": {
        "name": "Samsung A15 #5",
        "serial": "RF8W504EZNE",
        "model": "Samsung A15",
        "accounts": ["account41", "account42", "account43", "account44", "account45",
                     "account46", "account47", "account48", "account49", "account50"],
        "max_uploads_per_day": 40,
        "upload_interval_min": 300,
        "upload_interval_max": 900,
    },
    "device6": {
        "name": "Samsung A15 #6",
        "serial": "RF8W504EZNF",
        "model": "Samsung A15",
        "accounts": ["account51", "account52", "account53", "account54", "account55",
                     "account56", "account57", "account58", "account59", "account60"],
        "max_uploads_per_day": 40,
        "upload_interval_min": 300,
        "upload_interval_max": 900,
    },
    "device7": {
        "name": "Samsung A15 #7",
        "serial": "RF8W504EZNG",
        "model": "Samsung A15",
        "accounts": ["account61", "account62", "account63", "account64", "account65",
                     "account66", "account67", "account68", "account69", "account70"],
        "max_uploads_per_day": 40,
        "upload_interval_min": 300,
        "upload_interval_max": 900,
    },
    "device8": {
        "name": "Samsung A15 #8",
        "serial": "RF8W504EZNH",
        "model": "Samsung A15",
        "accounts": ["account71", "account72", "account73", "account74", "account75",
                     "account76", "account77", "account78", "account79", "account80"],
        "max_uploads_per_day": 40,
        "upload_interval_min": 300,
        "upload_interval_max": 900,
    },
    "device9": {
        "name": "Samsung A15 #9",
        "serial": "RF8W504EZNI",
        "model": "Samsung A15",
        "accounts": ["account81", "account82", "account83", "account84", "account85",
                     "account86", "account87", "account88", "account89", "account90"],
        "max_uploads_per_day": 40,
        "upload_interval_min": 300,
        "upload_interval_max": 900,
    },
    "device10": {
        "name": "Samsung A15 #10",
        "serial": "RF8W504EZNJ",
        "model": "Samsung A15",
        "accounts": ["account91", "account92", "account93", "account94", "account95",
                     "account96", "account97", "account98", "account99", "account100"],
        "max_uploads_per_day": 40,
        "upload_interval_min": 300,
        "upload_interval_max": 900,
    },
}

# ═══════════════════════════════════════════════════════════════════════════════
# SCREEN COORDINATES - TikTok UI Elements (Samsung A15 - 1080x2400)
# ═══════════════════════════════════════════════════════════════════════════════

COORDINATES = {
    # TikTok App Icon (Home screen position - adjust based on your layout)
    "tiktok_icon": (540, 1200),

    # Upload Flow
    "plus_button": (540, 2200),  # Bottom center "+" button
    "upload_button": (540, 2100),  # Upload from gallery
    "gallery_first_video": (180, 400),  # First video in gallery
    "next_button": (900, 2200),  # Next button after selecting video

    # Description/Caption
    "description_field": (540, 800),  # Text field for caption
    "description_input": (540, 400),  # Keyboard input area

    # Privacy Settings
    "privacy_button": (540, 1000),  # Who can view this video
    "public_option": (540, 800),  # Public option

    # Post Button
    "post_button": (900, 100),  # Post button (top right)

    # Account Switching
    "profile_button": (900, 2200),  # Profile tab
    "menu_button": (900, 100),  # Three dots menu
    "switch_account": (540, 600),  # Switch account option
    "account_selector": (540, 800),  # Account in list

    # Back/Navigation
    "back_button": (100, 100),  # Back button
    "home_button": (180, 2200),  # Home tab
}

# ═══════════════════════════════════════════════════════════════════════════════
# UPLOAD SETTINGS
# ═══════════════════════════════════════════════════════════════════════════════

UPLOAD_SETTINGS = {
    # Timing
    "delay_between_taps": 1.5,  # Seconds between UI taps
    "delay_after_upload": 3.0,  # Wait after clicking upload
    "delay_video_load": 5.0,  # Wait for video to load
    "delay_processing": 10.0,  # Wait for TikTok processing
    "delay_account_switch": 5.0,  # Wait after switching accounts

    # Retry Logic
    "max_retries": 3,
    "retry_delay": 10,

    # Video Settings
    "default_caption": "🔥 #fyp #viral #trending",
    "privacy": "public",  # public, friends, private

    # Safety
    "random_delay_variance": 0.3,  # ±30% variance in delays
    "human_like_swipes": True,  # Add slight curves to swipes
    "enable_screenshots": True,  # Take screenshots for debugging
}

# ═══════════════════════════════════════════════════════════════════════════════
# DASHBOARD CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

DASHBOARD_CONFIG = {
    "host": "0.0.0.0",  # Listen on all interfaces
    "port": 5000,
    "debug": False,
    "secret_key": "tiktok-automation-secret-key-change-this",  # Change in production
    "update_interval": 2,  # Seconds between real-time updates
}

# ═══════════════════════════════════════════════════════════════════════════════
# ADB CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

ADB_CONFIG = {
    "adb_path": "adb",  # Use 'adb' from PATH, or specify full path
    "connection_timeout": 10,
    "command_timeout": 30,
    "enable_wireless": False,  # Enable wireless ADB debugging
    "wireless_port": 5555,
}

# ═══════════════════════════════════════════════════════════════════════════════
# LOGGING CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

LOGGING_CONFIG = {
    "level": "INFO",  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "date_format": "%Y-%m-%d %H:%M:%S",
    "console_output": True,
    "file_output": True,
    "max_log_size": 10 * 1024 * 1024,  # 10 MB
    "backup_count": 5,
}

# ═══════════════════════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def get_device_by_account(account_name):
    """Find which device manages a specific account"""
    for device_id, device_config in DEVICES.items():
        if account_name in device_config["accounts"]:
            return device_id, device_config
    return None, None

def get_all_accounts():
    """Get list of all configured accounts"""
    accounts = []
    for device_config in DEVICES.values():
        accounts.extend(device_config["accounts"])
    return accounts

def get_upload_queue_path(account_name):
    """Get the upload queue CSV path for an account"""
    return UPLOAD_QUEUES_DIR / f"{account_name}.csv"

def get_total_daily_limit():
    """Calculate total uploads per day across all devices"""
    return sum(device["max_uploads_per_day"] for device in DEVICES.values())

# ═══════════════════════════════════════════════════════════════════════════════
# VALIDATION
# ═══════════════════════════════════════════════════════════════════════════════

def validate_config():
    """Validate configuration on startup"""
    issues = []

    # Check for duplicate accounts
    all_accounts = get_all_accounts()
    if len(all_accounts) != len(set(all_accounts)):
        issues.append("Duplicate accounts found in device configuration")

    # Check device serials
    serials = [d["serial"] for d in DEVICES.values()]
    if len(serials) != len(set(serials)):
        issues.append("Duplicate device serials found")

    # Check total capacity
    total_limit = get_total_daily_limit()
    if total_limit < 400:
        issues.append(f"Total daily upload limit ({total_limit}) is less than target (400)")

    return issues

if __name__ == "__main__":
    # Validate configuration
    issues = validate_config()
    if issues:
        print("⚠️  Configuration Issues:")
        for issue in issues:
            print(f"   - {issue}")
    else:
        print("✅ Configuration validated successfully")

    print(f"\n📊 Configuration Summary:")
    print(f"   Devices: {len(DEVICES)}")
    print(f"   Total Accounts: {len(get_all_accounts())}")
    print(f"   Daily Upload Limit: {get_total_daily_limit()}")
