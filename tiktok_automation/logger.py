"""
Logging System with Database Integration
Beautiful console output with color coding
"""

import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional
import config


class ColoredFormatter(logging.Formatter):
    """Custom formatter with color support for console output"""

    # ANSI color codes
    COLORS = {
        'DEBUG': '\033[36m',      # Cyan
        'INFO': '\033[32m',       # Green
        'WARNING': '\033[33m',    # Yellow
        'ERROR': '\033[31m',      # Red
        'CRITICAL': '\033[35m',   # Magenta
        'RESET': '\033[0m',       # Reset
        'BOLD': '\033[1m',        # Bold
    }

    def format(self, record):
        """Format log record with colors"""
        # Add color to level name
        levelname = record.levelname
        if levelname in self.COLORS:
            record.levelname = (
                f"{self.COLORS[levelname]}{self.COLORS['BOLD']}"
                f"{levelname:8}{self.COLORS['RESET']}"
            )

        # Format the message
        formatted = super().format(record)

        return formatted


class TikTokLogger:
    """Custom logger for TikTok automation system"""

    def __init__(self, name: str = "TikTokAutomation", db=None):
        """Initialize logger"""
        self.name = name
        self.db = db
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, config.LOGGING_CONFIG['level']))

        # Remove existing handlers
        self.logger.handlers = []

        # Console handler with colors
        if config.LOGGING_CONFIG['log_to_console']:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(logging.DEBUG)
            console_formatter = ColoredFormatter(
                '%(asctime)s | %(levelname)s | %(message)s',
                datefmt='%H:%M:%S'
            )
            console_handler.setFormatter(console_formatter)
            self.logger.addHandler(console_handler)

        # File handler
        if config.LOGGING_CONFIG['log_to_file']:
            log_file = config.LOGS_DIR / f"tiktok_automation_{datetime.now():%Y%m%d}.log"
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setLevel(logging.DEBUG)
            file_formatter = logging.Formatter(
                config.LOGGING_CONFIG['format'],
                datefmt=config.LOGGING_CONFIG['date_format']
            )
            file_handler.setFormatter(file_formatter)
            self.logger.addHandler(file_handler)

    def debug(self, message: str, **kwargs):
        """Log debug message"""
        self.logger.debug(message)
        if self.db:
            self.db.log('DEBUG', self.name, message, kwargs)

    def info(self, message: str, **kwargs):
        """Log info message"""
        self.logger.info(message)
        if self.db:
            self.db.log('INFO', self.name, message, kwargs)

    def warning(self, message: str, **kwargs):
        """Log warning message"""
        self.logger.warning(message)
        if self.db:
            self.db.log('WARNING', self.name, message, kwargs)

    def error(self, message: str, **kwargs):
        """Log error message"""
        self.logger.error(message)
        if self.db:
            self.db.log('ERROR', self.name, message, kwargs)

    def critical(self, message: str, **kwargs):
        """Log critical message"""
        self.logger.critical(message)
        if self.db:
            self.db.log('CRITICAL', self.name, message, kwargs)

    def upload_start(self, device_id: str, account_id: str, video_name: str):
        """Log upload start"""
        self.info(
            f"🚀 Starting upload | Device: {device_id} | Account: {account_id} | Video: {video_name}",
            device_id=device_id,
            account_id=account_id,
            video_name=video_name
        )

    def upload_success(self, device_id: str, account_id: str, video_name: str, duration: float):
        """Log successful upload"""
        self.info(
            f"✅ Upload successful | Device: {device_id} | Account: {account_id} | "
            f"Video: {video_name} | Duration: {duration:.1f}s",
            device_id=device_id,
            account_id=account_id,
            video_name=video_name,
            duration=duration
        )

    def upload_failed(self, device_id: str, account_id: str, video_name: str, error: str):
        """Log failed upload"""
        self.error(
            f"❌ Upload failed | Device: {device_id} | Account: {account_id} | "
            f"Video: {video_name} | Error: {error}",
            device_id=device_id,
            account_id=account_id,
            video_name=video_name,
            error=error
        )

    def device_connected(self, device_id: str, device_name: str):
        """Log device connection"""
        self.info(
            f"📱 Device connected | {device_id}: {device_name}",
            device_id=device_id,
            device_name=device_name
        )

    def device_disconnected(self, device_id: str, device_name: str):
        """Log device disconnection"""
        self.warning(
            f"📴 Device disconnected | {device_id}: {device_name}",
            device_id=device_id,
            device_name=device_name
        )

    def account_switch(self, device_id: str, from_account: str, to_account: str):
        """Log account switch"""
        self.info(
            f"🔄 Switching account | Device: {device_id} | From: {from_account} | To: {to_account}",
            device_id=device_id,
            from_account=from_account,
            to_account=to_account
        )

    def daily_stats(self, total_uploads: int, successful: int, failed: int, success_rate: float):
        """Log daily statistics"""
        self.info(
            f"📊 Daily Stats | Total: {total_uploads} | Success: {successful} | "
            f"Failed: {failed} | Success Rate: {success_rate:.1f}%",
            total_uploads=total_uploads,
            successful=successful,
            failed=failed,
            success_rate=success_rate
        )

    def print_banner(self):
        """Print startup banner"""
        banner = """
╔══════════════════════════════════════════════════════════════════════════╗
║                                                                          ║
║                    TikTok Automation System v1.0                         ║
║                   Apple-Inspired Premium Dashboard                      ║
║                                                                          ║
║  ┌────────────────────────────────────────────────────────────────────┐ ║
║  │  Scalability: 10+ Devices | 100+ Accounts | 400+ Daily Uploads    │ ║
║  │  Technology: Python + ADB + Flask + WebSocket + SQLite            │ ║
║  │  Interface: Premium Apple-Style Web Dashboard                     │ ║
║  └────────────────────────────────────────────────────────────────────┘ ║
║                                                                          ║
╚══════════════════════════════════════════════════════════════════════════╝
        """
        print(banner)
        self.info("System starting up...")

    def print_summary(self, devices: int, accounts: int, videos: int):
        """Print system summary"""
        self.info(f"✓ Devices ready: {devices}")
        self.info(f"✓ Accounts configured: {accounts}")
        self.info(f"✓ Videos queued: {videos}")
        self.info("✓ Dashboard server ready")
        self.info("=" * 80)


# Create global logger instance
logger = TikTokLogger()

if __name__ == "__main__":
    # Test the logger
    logger.print_banner()
    logger.info("This is an info message")
    logger.warning("This is a warning message")
    logger.error("This is an error message")
    logger.upload_start("device1", "account1", "test_video.mp4")
    logger.upload_success("device1", "account1", "test_video.mp4", 45.3)
    logger.daily_stats(387, 381, 6, 98.5)
