"""
TikTok Automation System - Logging Module
=========================================

This module provides comprehensive logging with:
- Colored console output
- File logging with rotation
- Upload statistics tracking
- Session summaries
"""

import logging
import os
import sys
from datetime import datetime
from typing import Dict, List, Optional
from logging.handlers import RotatingFileHandler
import time
import json

from config import (
    LOGS_DIR,
    LOG_FILE_FORMAT,
    CONSOLE_LOG_LEVEL,
    FILE_LOG_LEVEL,
    MAX_LOG_SIZE,
    LOG_BACKUP_COUNT
)


# ANSI color codes for terminal output
class Colors:
    """ANSI color codes for colored terminal output."""
    RESET = '\033[0m'
    BOLD = '\033[1m'

    # Foreground colors
    BLACK = '\033[30m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN = '\033[36m'
    WHITE = '\033[37m'

    # Background colors
    BG_RED = '\033[41m'
    BG_GREEN = '\033[42m'
    BG_YELLOW = '\033[43m'
    BG_BLUE = '\033[44m'


class ColoredFormatter(logging.Formatter):
    """
    Custom formatter that adds colors to console log output.
    """

    # Color mapping for different log levels
    LEVEL_COLORS = {
        'DEBUG': Colors.BLUE,
        'INFO': Colors.CYAN,
        'WARNING': Colors.YELLOW,
        'ERROR': Colors.RED,
        'CRITICAL': Colors.BG_RED + Colors.WHITE,
        'SUCCESS': Colors.GREEN,
    }

    def format(self, record):
        """Format log record with colors."""
        # Add color to level name
        levelname = record.levelname
        if levelname in self.LEVEL_COLORS:
            record.levelname = (
                f"{self.LEVEL_COLORS[levelname]}{levelname}{Colors.RESET}"
            )

        # Format the message
        formatted = super().format(record)

        return formatted


class UploadLogger:
    """
    Comprehensive logger for TikTok upload automation.

    Provides:
    - Colored console logging
    - File logging with rotation
    - Upload statistics tracking
    - Session summaries
    """

    def __init__(self, session_name: Optional[str] = None):
        """
        Initialize the logger.

        Args:
            session_name: Optional name for this logging session
        """
        self.session_name = session_name or f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.session_start_time = time.time()

        # Statistics tracking
        self.stats = {
            'total_uploads': 0,
            'successful_uploads': 0,
            'failed_uploads': 0,
            'uploads_by_device': {},
            'uploads_by_account': {},
            'upload_times': [],  # List of upload durations
            'errors': [],  # List of error messages
        }

        # Set up logging
        self.logger = self._setup_logger()

        # Add SUCCESS level
        logging.SUCCESS = 25  # Between INFO and WARNING
        logging.addLevelName(logging.SUCCESS, 'SUCCESS')

        # Add success method to logger
        def success(message, *args, **kwargs):
            if self.logger.isEnabledFor(logging.SUCCESS):
                self.logger._log(logging.SUCCESS, message, args, **kwargs)

        self.logger.success = success

    def _setup_logger(self) -> logging.Logger:
        """
        Set up logger with console and file handlers.

        Returns:
            Configured logger instance
        """
        # Create logger
        logger = logging.getLogger(f'TikTokUploader_{self.session_name}')
        logger.setLevel(logging.DEBUG)

        # Remove existing handlers
        logger.handlers = []

        # Console handler with colors
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, CONSOLE_LOG_LEVEL))

        console_format = ColoredFormatter(
            '%(levelname)-8s | %(message)s',
            datefmt='%H:%M:%S'
        )
        console_handler.setFormatter(console_format)
        logger.addHandler(console_handler)

        # File handler with rotation
        log_filename = datetime.now().strftime(LOG_FILE_FORMAT)
        log_filepath = os.path.join(LOGS_DIR, log_filename)

        file_handler = RotatingFileHandler(
            log_filepath,
            maxBytes=MAX_LOG_SIZE,
            backupCount=LOG_BACKUP_COUNT,
            encoding='utf-8'
        )
        file_handler.setLevel(getattr(logging, FILE_LOG_LEVEL))

        file_format = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_format)
        logger.addHandler(file_handler)

        # Log session start
        logger.info("=" * 70)
        logger.info(f"TikTok Upload Session Started: {self.session_name}")
        logger.info(f"Log file: {log_filepath}")
        logger.info("=" * 70)

        return logger

    def info(self, message: str):
        """Log info message."""
        self.logger.info(message)

    def debug(self, message: str):
        """Log debug message."""
        self.logger.debug(message)

    def warning(self, message: str):
        """Log warning message."""
        self.logger.warning(message)

    def error(self, message: str):
        """Log error message and track in statistics."""
        self.logger.error(message)
        self.stats['errors'].append({
            'timestamp': datetime.now().isoformat(),
            'message': message
        })

    def success(self, message: str):
        """Log success message."""
        self.logger.success(message)

    def critical(self, message: str):
        """Log critical message."""
        self.logger.critical(message)

    def log_upload_start(self, video_file: str, account: str, device: str):
        """
        Log the start of an upload.

        Args:
            video_file: Name of video file being uploaded
            account: TikTok account name
            device: Device name/ID
        """
        self.stats['total_uploads'] += 1
        self.info(f"Starting upload: {video_file}")
        self.info(f"  Account: {account}")
        self.info(f"  Device: {device}")

    def log_upload_success(self, video_file: str, account: str, device: str, duration: float):
        """
        Log successful upload and update statistics.

        Args:
            video_file: Name of video file uploaded
            account: TikTok account name
            device: Device name/ID
            duration: Upload duration in seconds
        """
        self.stats['successful_uploads'] += 1
        self.stats['upload_times'].append(duration)

        # Track by device
        if device not in self.stats['uploads_by_device']:
            self.stats['uploads_by_device'][device] = 0
        self.stats['uploads_by_device'][device] += 1

        # Track by account
        if account not in self.stats['uploads_by_account']:
            self.stats['uploads_by_account'][account] = 0
        self.stats['uploads_by_account'][account] += 1

        self.success(f"Upload successful: {video_file} ({duration:.1f}s)")

    def log_upload_failure(self, video_file: str, account: str, device: str, reason: str):
        """
        Log failed upload and update statistics.

        Args:
            video_file: Name of video file that failed
            account: TikTok account name
            device: Device name/ID
            reason: Failure reason
        """
        self.stats['failed_uploads'] += 1
        self.error(f"Upload failed: {video_file}")
        self.error(f"  Reason: {reason}")

    def log_device_action(self, device: str, action: str, details: str = ""):
        """
        Log a device action.

        Args:
            device: Device name/ID
            action: Action performed (e.g., "tap", "swipe", "type")
            details: Additional details about the action
        """
        message = f"[{device}] {action}"
        if details:
            message += f" - {details}"
        self.debug(message)

    def log_account_switch(self, device: str, from_account: str, to_account: str, mode: str):
        """
        Log account switching.

        Args:
            device: Device name/ID
            from_account: Previous account
            to_account: New account
            mode: Switching mode ('auto' or 'manual')
        """
        self.info(f"[{device}] Switching account: {from_account} -> {to_account} ({mode} mode)")

    def print_progress(self, current: int, total: int, device: str = ""):
        """
        Print upload progress.

        Args:
            current: Current upload number
            total: Total uploads to process
            device: Optional device name
        """
        percentage = (current / total) * 100 if total > 0 else 0
        device_str = f" [{device}]" if device else ""
        self.info(f"Progress{device_str}: {current}/{total} ({percentage:.1f}%)")

    def print_statistics(self):
        """Print session statistics summary."""
        session_duration = time.time() - self.session_start_time

        self.info("=" * 70)
        self.info("SESSION STATISTICS")
        self.info("=" * 70)

        # Overall statistics
        self.info(f"Session Duration: {self._format_duration(session_duration)}")
        self.info(f"Total Uploads: {self.stats['total_uploads']}")
        self.info(f"Successful: {self.stats['successful_uploads']}")
        self.info(f"Failed: {self.stats['failed_uploads']}")

        # Success rate
        if self.stats['total_uploads'] > 0:
            success_rate = (self.stats['successful_uploads'] / self.stats['total_uploads']) * 100
            self.info(f"Success Rate: {success_rate:.1f}%")

        # Average upload time
        if self.stats['upload_times']:
            avg_time = sum(self.stats['upload_times']) / len(self.stats['upload_times'])
            min_time = min(self.stats['upload_times'])
            max_time = max(self.stats['upload_times'])
            self.info(f"Average Upload Time: {avg_time:.1f}s")
            self.info(f"Fastest Upload: {min_time:.1f}s")
            self.info(f"Slowest Upload: {max_time:.1f}s")

        # Uploads by device
        if self.stats['uploads_by_device']:
            self.info("")
            self.info("Uploads by Device:")
            for device, count in sorted(self.stats['uploads_by_device'].items()):
                self.info(f"  {device}: {count}")

        # Uploads by account
        if self.stats['uploads_by_account']:
            self.info("")
            self.info("Uploads by Account:")
            for account, count in sorted(self.stats['uploads_by_account'].items()):
                self.info(f"  {account}: {count}")

        # Errors summary
        if self.stats['errors']:
            self.info("")
            self.warning(f"Total Errors: {len(self.stats['errors'])}")
            self.info("Recent Errors:")
            for error in self.stats['errors'][-5:]:  # Show last 5 errors
                self.error(f"  {error['timestamp']}: {error['message']}")

        self.info("=" * 70)

    def save_statistics(self, filepath: Optional[str] = None):
        """
        Save statistics to JSON file.

        Args:
            filepath: Path to save file (auto-generated if not provided)
        """
        if filepath is None:
            filename = f"stats_{self.session_name}.json"
            filepath = os.path.join(LOGS_DIR, filename)

        stats_data = {
            'session_name': self.session_name,
            'session_start': datetime.fromtimestamp(self.session_start_time).isoformat(),
            'session_end': datetime.now().isoformat(),
            'session_duration_seconds': time.time() - self.session_start_time,
            'statistics': self.stats
        }

        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(stats_data, f, indent=2, ensure_ascii=False)
            self.info(f"Statistics saved to: {filepath}")
        except Exception as e:
            self.error(f"Failed to save statistics: {str(e)}")

    def _format_duration(self, seconds: float) -> str:
        """
        Format duration in seconds to human-readable string.

        Args:
            seconds: Duration in seconds

        Returns:
            Formatted string (e.g., "1h 23m 45s")
        """
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)

        parts = []
        if hours > 0:
            parts.append(f"{hours}h")
        if minutes > 0:
            parts.append(f"{minutes}m")
        parts.append(f"{secs}s")

        return " ".join(parts)

    def log_separator(self, char: str = "-", length: int = 70):
        """
        Log a separator line.

        Args:
            char: Character to use for separator
            length: Length of separator line
        """
        self.info(char * length)

    def close(self):
        """Close logger and print final statistics."""
        self.print_statistics()
        self.save_statistics()
        self.info("Logger closed")

        # Close handlers
        for handler in self.logger.handlers:
            handler.close()


# Convenience functions for quick logging without creating logger instance
def quick_log_info(message: str):
    """Quick info log without creating logger instance."""
    print(f"{Colors.CYAN}INFO{Colors.RESET}     | {message}")


def quick_log_success(message: str):
    """Quick success log without creating logger instance."""
    print(f"{Colors.GREEN}SUCCESS{Colors.RESET}  | {message}")


def quick_log_warning(message: str):
    """Quick warning log without creating logger instance."""
    print(f"{Colors.YELLOW}WARNING{Colors.RESET}  | {message}")


def quick_log_error(message: str):
    """Quick error log without creating logger instance."""
    print(f"{Colors.RED}ERROR{Colors.RESET}    | {message}")
