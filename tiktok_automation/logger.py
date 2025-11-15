"""
TikTok Automation - Logging System
Comprehensive logging with console and file output
"""

import logging
import sys
from datetime import datetime
from pathlib import Path
from logging.handlers import RotatingFileHandler
from typing import Optional
import config


class ColoredFormatter(logging.Formatter):
    """Custom formatter with colors for console output"""

    # ANSI color codes
    COLORS = {
        'DEBUG': '\033[36m',      # Cyan
        'INFO': '\033[32m',       # Green
        'WARNING': '\033[33m',    # Yellow
        'ERROR': '\033[31m',      # Red
        'CRITICAL': '\033[35m',   # Magenta
        'RESET': '\033[0m'        # Reset
    }

    # Emoji icons for different log levels
    ICONS = {
        'DEBUG': '🔍',
        'INFO': 'ℹ️ ',
        'WARNING': '⚠️ ',
        'ERROR': '❌',
        'CRITICAL': '🚨',
    }

    def format(self, record):
        # Add color to level name
        levelname = record.levelname
        if levelname in self.COLORS:
            record.levelname = (
                f"{self.COLORS[levelname]}"
                f"{self.ICONS.get(levelname, '')} {levelname}"
                f"{self.COLORS['RESET']}"
            )

        # Format the message
        return super().format(record)


class TikTokLogger:
    """Enhanced logger for TikTok automation system"""

    def __init__(self, name: str = "TikTokAutomation",
                 log_dir: Path = config.LOGS_DIR):
        self.name = name
        self.log_dir = log_dir
        self.log_dir.mkdir(parents=True, exist_ok=True)

        # Create logger
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, config.LOGGING_CONFIG["level"]))

        # Prevent duplicate handlers
        if self.logger.handlers:
            self.logger.handlers.clear()

        # Add handlers
        self._add_console_handler()
        self._add_file_handler()

    def _add_console_handler(self):
        """Add colored console handler"""
        if not config.LOGGING_CONFIG["console_output"]:
            return

        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.DEBUG)

        # Use colored formatter for console
        console_formatter = ColoredFormatter(
            fmt='%(levelname)s | %(message)s',
            datefmt=config.LOGGING_CONFIG["date_format"]
        )
        console_handler.setFormatter(console_formatter)
        self.logger.addHandler(console_handler)

    def _add_file_handler(self):
        """Add rotating file handler"""
        if not config.LOGGING_CONFIG["file_output"]:
            return

        # Create log file path with timestamp
        log_file = self.log_dir / f"tiktok_automation_{datetime.now().strftime('%Y%m%d')}.log"

        # Rotating file handler (10 MB max, keep 5 backups)
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=config.LOGGING_CONFIG["max_log_size"],
            backupCount=config.LOGGING_CONFIG["backup_count"]
        )
        file_handler.setLevel(logging.DEBUG)

        # Plain formatter for file (no colors)
        file_formatter = logging.Formatter(
            fmt=config.LOGGING_CONFIG["format"],
            datefmt=config.LOGGING_CONFIG["date_format"]
        )
        file_handler.setFormatter(file_formatter)
        self.logger.addHandler(file_handler)

    # ═══════════════════════════════════════════════════════════════════════════
    # LOGGING METHODS
    # ═══════════════════════════════════════════════════════════════════════════

    def debug(self, message: str, device_id: Optional[str] = None,
              account: Optional[str] = None):
        """Log debug message"""
        msg = self._format_message(message, device_id, account)
        self.logger.debug(msg)

    def info(self, message: str, device_id: Optional[str] = None,
             account: Optional[str] = None):
        """Log info message"""
        msg = self._format_message(message, device_id, account)
        self.logger.info(msg)

    def warning(self, message: str, device_id: Optional[str] = None,
                account: Optional[str] = None):
        """Log warning message"""
        msg = self._format_message(message, device_id, account)
        self.logger.warning(msg)

    def error(self, message: str, device_id: Optional[str] = None,
              account: Optional[str] = None, exc_info: bool = False):
        """Log error message"""
        msg = self._format_message(message, device_id, account)
        self.logger.error(msg, exc_info=exc_info)

    def critical(self, message: str, device_id: Optional[str] = None,
                 account: Optional[str] = None, exc_info: bool = False):
        """Log critical message"""
        msg = self._format_message(message, device_id, account)
        self.logger.critical(msg, exc_info=exc_info)

    def _format_message(self, message: str, device_id: Optional[str] = None,
                       account: Optional[str] = None) -> str:
        """Format message with device and account context"""
        parts = []

        if device_id:
            parts.append(f"[{device_id}]")

        if account:
            parts.append(f"[{account}]")

        parts.append(message)

        return " ".join(parts)

    # ═══════════════════════════════════════════════════════════════════════════
    # SPECIALIZED LOGGING
    # ═══════════════════════════════════════════════════════════════════════════

    def log_upload_start(self, device_id: str, account: str, video_path: str):
        """Log upload start"""
        self.info(
            f"Starting upload: {Path(video_path).name}",
            device_id=device_id,
            account=account
        )

    def log_upload_success(self, device_id: str, account: str,
                          video_path: str, duration: float):
        """Log successful upload"""
        self.info(
            f"✅ Upload completed in {duration:.1f}s: {Path(video_path).name}",
            device_id=device_id,
            account=account
        )

    def log_upload_failure(self, device_id: str, account: str,
                          video_path: str, error: str):
        """Log failed upload"""
        self.error(
            f"Upload failed: {Path(video_path).name} - {error}",
            device_id=device_id,
            account=account
        )

    def log_device_connected(self, device_id: str, serial: str):
        """Log device connection"""
        self.info(f"Device connected: {serial}", device_id=device_id)

    def log_device_disconnected(self, device_id: str, serial: str):
        """Log device disconnection"""
        self.warning(f"Device disconnected: {serial}", device_id=device_id)

    def log_account_switch(self, device_id: str, from_account: str, to_account: str):
        """Log account switching"""
        self.info(f"Switching account: {from_account} → {to_account}", device_id=device_id)

    def log_system_start(self):
        """Log system startup"""
        self.info("=" * 80)
        self.info("🚀 TikTok Automation System Started")
        self.info(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.info(f"📱 Devices: {len(config.DEVICES)}")
        self.info(f"👤 Accounts: {len(config.get_all_accounts())}")
        self.info(f"🎯 Daily Target: {config.get_total_daily_limit()} uploads")
        self.info("=" * 80)

    def log_system_stop(self):
        """Log system shutdown"""
        self.info("=" * 80)
        self.info("🛑 TikTok Automation System Stopped")
        self.info(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.info("=" * 80)

    def log_statistics(self, stats: dict):
        """Log statistics summary"""
        self.info("=" * 80)
        self.info("📊 Statistics Summary")
        self.info(f"   Total Uploads: {stats.get('total_uploads', 0)}")
        self.info(f"   Successful: {stats.get('successful_uploads', 0)}")
        self.info(f"   Failed: {stats.get('failed_uploads', 0)}")
        self.info(f"   Success Rate: {stats.get('success_rate', 0):.1f}%")
        self.info(f"   Active Devices: {stats.get('active_devices', 0)}")
        self.info(f"   Active Accounts: {stats.get('active_accounts', 0)}")
        self.info("=" * 80)


# ═══════════════════════════════════════════════════════════════════════════════
# GLOBAL LOGGER INSTANCE
# ═══════════════════════════════════════════════════════════════════════════════

# Create a global logger instance that can be imported by other modules
logger = TikTokLogger()


# ═══════════════════════════════════════════════════════════════════════════════
# PERFORMANCE TRACKING
# ═══════════════════════════════════════════════════════════════════════════════

class PerformanceTracker:
    """Track performance metrics for operations"""

    def __init__(self, operation_name: str, logger: TikTokLogger = logger):
        self.operation_name = operation_name
        self.logger = logger
        self.start_time = None
        self.end_time = None

    def __enter__(self):
        """Start tracking"""
        self.start_time = datetime.now()
        self.logger.debug(f"⏱️  Started: {self.operation_name}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Stop tracking and log duration"""
        self.end_time = datetime.now()
        duration = (self.end_time - self.start_time).total_seconds()

        if exc_type is None:
            self.logger.debug(f"✅ Completed: {self.operation_name} ({duration:.2f}s)")
        else:
            self.logger.error(
                f"❌ Failed: {self.operation_name} ({duration:.2f}s) - {exc_val}"
            )

    def get_duration(self) -> float:
        """Get operation duration in seconds"""
        if self.start_time and self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return 0.0


# ═══════════════════════════════════════════════════════════════════════════════
# USAGE EXAMPLES
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    # Test logger
    print("Testing TikTok Logger...\n")

    # System messages
    logger.log_system_start()

    # Regular logging
    logger.debug("This is a debug message")
    logger.info("This is an info message")
    logger.warning("This is a warning message")
    logger.error("This is an error message")

    # Device-specific logging
    logger.info("Device initialized", device_id="device1")
    logger.info("Processing upload", device_id="device1", account="account1")

    # Upload logging
    logger.log_upload_start("device1", "account1", "/path/to/video.mp4")
    logger.log_upload_success("device1", "account1", "/path/to/video.mp4", 45.5)
    logger.log_upload_failure("device1", "account2", "/path/to/video2.mp4", "Network error")

    # Device events
    logger.log_device_connected("device1", "ABC123")
    logger.log_account_switch("device1", "account1", "account2")

    # Statistics
    stats = {
        "total_uploads": 387,
        "successful_uploads": 381,
        "failed_uploads": 6,
        "success_rate": 98.5,
        "active_devices": 9,
        "active_accounts": 42
    }
    logger.log_statistics(stats)

    # Performance tracking
    print("\n\nTesting Performance Tracker...\n")
    with PerformanceTracker("Upload Operation"):
        import time
        time.sleep(0.5)  # Simulate work

    logger.log_system_stop()

    print("\n✅ Logger test completed!")
