"""
TikTok Automation - Database Management
SQLite database for statistics, logs, and upload tracking
"""

import sqlite3
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import config

class Database:
    """Manages SQLite database for TikTok automation system"""

    def __init__(self, db_path: Path = config.DATABASE_PATH):
        self.db_path = db_path
        self.conn = None
        self.cursor = None
        self._init_database()

    def _init_database(self):
        """Initialize database and create tables if they don't exist"""
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row  # Enable column access by name
        self.cursor = self.conn.cursor()
        self._create_tables()

    def _create_tables(self):
        """Create all necessary database tables"""

        # Uploads Table - Track all upload attempts
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS uploads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                device_id TEXT NOT NULL,
                account_name TEXT NOT NULL,
                video_path TEXT NOT NULL,
                video_filename TEXT NOT NULL,
                caption TEXT,
                status TEXT NOT NULL,
                error_message TEXT,
                upload_duration REAL,
                retry_count INTEGER DEFAULT 0,
                metadata TEXT
            )
        ''')

        # Devices Table - Track device status and statistics
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS devices (
                device_id TEXT PRIMARY KEY,
                device_name TEXT NOT NULL,
                serial TEXT NOT NULL,
                model TEXT NOT NULL,
                status TEXT DEFAULT 'idle',
                last_activity DATETIME,
                total_uploads INTEGER DEFAULT 0,
                successful_uploads INTEGER DEFAULT 0,
                failed_uploads INTEGER DEFAULT 0,
                current_account TEXT,
                is_connected INTEGER DEFAULT 0,
                metadata TEXT
            )
        ''')

        # Accounts Table - Track account usage and statistics
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS accounts (
                account_name TEXT PRIMARY KEY,
                device_id TEXT NOT NULL,
                status TEXT DEFAULT 'idle',
                last_upload DATETIME,
                total_uploads INTEGER DEFAULT 0,
                uploads_today INTEGER DEFAULT 0,
                successful_uploads INTEGER DEFAULT 0,
                failed_uploads INTEGER DEFAULT 0,
                is_logged_in INTEGER DEFAULT 0,
                metadata TEXT
            )
        ''')

        # Daily Statistics - Aggregate daily stats
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS daily_stats (
                date DATE PRIMARY KEY,
                total_uploads INTEGER DEFAULT 0,
                successful_uploads INTEGER DEFAULT 0,
                failed_uploads INTEGER DEFAULT 0,
                active_devices INTEGER DEFAULT 0,
                active_accounts INTEGER DEFAULT 0,
                total_upload_time REAL DEFAULT 0,
                metadata TEXT
            )
        ''')

        # Activity Log - General system activity log
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS activity_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                level TEXT NOT NULL,
                device_id TEXT,
                account_name TEXT,
                event_type TEXT NOT NULL,
                message TEXT NOT NULL,
                metadata TEXT
            )
        ''')

        # Create indexes for better query performance
        self.cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_uploads_timestamp
            ON uploads(timestamp DESC)
        ''')
        self.cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_uploads_account
            ON uploads(account_name)
        ''')
        self.cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_uploads_device
            ON uploads(device_id)
        ''')
        self.cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_uploads_status
            ON uploads(status)
        ''')
        self.cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_activity_timestamp
            ON activity_log(timestamp DESC)
        ''')

        self.conn.commit()

    # ═══════════════════════════════════════════════════════════════════════════
    # UPLOAD TRACKING
    # ═══════════════════════════════════════════════════════════════════════════

    def log_upload(self, device_id: str, account_name: str, video_path: str,
                   caption: str, status: str, error_message: str = None,
                   upload_duration: float = None, retry_count: int = 0,
                   metadata: dict = None) -> int:
        """Log an upload attempt"""
        self.cursor.execute('''
            INSERT INTO uploads (
                device_id, account_name, video_path, video_filename,
                caption, status, error_message, upload_duration,
                retry_count, metadata
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            device_id,
            account_name,
            video_path,
            Path(video_path).name,
            caption,
            status,
            error_message,
            upload_duration,
            retry_count,
            json.dumps(metadata) if metadata else None
        ))
        self.conn.commit()
        return self.cursor.lastrowid

    def update_upload_status(self, upload_id: int, status: str,
                             error_message: str = None,
                             upload_duration: float = None):
        """Update the status of an upload"""
        self.cursor.execute('''
            UPDATE uploads
            SET status = ?, error_message = ?, upload_duration = ?
            WHERE id = ?
        ''', (status, error_message, upload_duration, upload_id))
        self.conn.commit()

    def get_recent_uploads(self, limit: int = 50) -> List[Dict]:
        """Get recent uploads"""
        self.cursor.execute('''
            SELECT * FROM uploads
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (limit,))
        return [dict(row) for row in self.cursor.fetchall()]

    def get_uploads_by_account(self, account_name: str, limit: int = 50) -> List[Dict]:
        """Get uploads for a specific account"""
        self.cursor.execute('''
            SELECT * FROM uploads
            WHERE account_name = ?
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (account_name, limit))
        return [dict(row) for row in self.cursor.fetchall()]

    def get_uploads_by_device(self, device_id: str, limit: int = 50) -> List[Dict]:
        """Get uploads for a specific device"""
        self.cursor.execute('''
            SELECT * FROM uploads
            WHERE device_id = ?
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (device_id, limit))
        return [dict(row) for row in self.cursor.fetchall()]

    # ═══════════════════════════════════════════════════════════════════════════
    # DEVICE MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════════

    def update_device_status(self, device_id: str, status: str,
                            current_account: str = None,
                            is_connected: bool = None):
        """Update device status"""
        updates = ["status = ?", "last_activity = CURRENT_TIMESTAMP"]
        params = [status]

        if current_account is not None:
            updates.append("current_account = ?")
            params.append(current_account)

        if is_connected is not None:
            updates.append("is_connected = ?")
            params.append(1 if is_connected else 0)

        params.append(device_id)

        self.cursor.execute(f'''
            INSERT INTO devices (device_id, device_name, serial, model)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(device_id) DO UPDATE SET {", ".join(updates)}
        ''', (
            device_id,
            config.DEVICES.get(device_id, {}).get("name", "Unknown"),
            config.DEVICES.get(device_id, {}).get("serial", "Unknown"),
            config.DEVICES.get(device_id, {}).get("model", "Unknown"),
            *params[:-1]
        ))
        self.conn.commit()

    def increment_device_stats(self, device_id: str, success: bool):
        """Increment device upload statistics"""
        if success:
            self.cursor.execute('''
                UPDATE devices
                SET total_uploads = total_uploads + 1,
                    successful_uploads = successful_uploads + 1,
                    last_activity = CURRENT_TIMESTAMP
                WHERE device_id = ?
            ''', (device_id,))
        else:
            self.cursor.execute('''
                UPDATE devices
                SET total_uploads = total_uploads + 1,
                    failed_uploads = failed_uploads + 1,
                    last_activity = CURRENT_TIMESTAMP
                WHERE device_id = ?
            ''', (device_id,))
        self.conn.commit()

    def get_device_stats(self, device_id: str) -> Optional[Dict]:
        """Get statistics for a specific device"""
        self.cursor.execute('SELECT * FROM devices WHERE device_id = ?', (device_id,))
        row = self.cursor.fetchone()
        return dict(row) if row else None

    def get_all_devices(self) -> List[Dict]:
        """Get all devices with their statistics"""
        self.cursor.execute('SELECT * FROM devices')
        return [dict(row) for row in self.cursor.fetchall()]

    # ═══════════════════════════════════════════════════════════════════════════
    # ACCOUNT MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════════

    def update_account_status(self, account_name: str, device_id: str,
                             status: str, is_logged_in: bool = None):
        """Update account status"""
        updates = ["status = ?"]
        params = [status]

        if is_logged_in is not None:
            updates.append("is_logged_in = ?")
            params.append(1 if is_logged_in else 0)

        params.extend([account_name, device_id])

        self.cursor.execute(f'''
            INSERT INTO accounts (account_name, device_id)
            VALUES (?, ?)
            ON CONFLICT(account_name) DO UPDATE SET {", ".join(updates)}
        ''', (account_name, device_id, *params[:-2]))
        self.conn.commit()

    def increment_account_stats(self, account_name: str, success: bool):
        """Increment account upload statistics"""
        if success:
            self.cursor.execute('''
                UPDATE accounts
                SET total_uploads = total_uploads + 1,
                    uploads_today = uploads_today + 1,
                    successful_uploads = successful_uploads + 1,
                    last_upload = CURRENT_TIMESTAMP
                WHERE account_name = ?
            ''', (account_name,))
        else:
            self.cursor.execute('''
                UPDATE accounts
                SET total_uploads = total_uploads + 1,
                    uploads_today = uploads_today + 1,
                    failed_uploads = failed_uploads + 1,
                    last_upload = CURRENT_TIMESTAMP
                WHERE account_name = ?
            ''', (account_name,))
        self.conn.commit()

    def reset_daily_account_stats(self):
        """Reset daily upload counts for all accounts (run at midnight)"""
        self.cursor.execute('UPDATE accounts SET uploads_today = 0')
        self.conn.commit()

    def get_account_stats(self, account_name: str) -> Optional[Dict]:
        """Get statistics for a specific account"""
        self.cursor.execute('SELECT * FROM accounts WHERE account_name = ?', (account_name,))
        row = self.cursor.fetchone()
        return dict(row) if row else None

    def get_all_accounts(self) -> List[Dict]:
        """Get all accounts with their statistics"""
        self.cursor.execute('SELECT * FROM accounts ORDER BY account_name')
        return [dict(row) for row in self.cursor.fetchall()]

    # ═══════════════════════════════════════════════════════════════════════════
    # STATISTICS & ANALYTICS
    # ═══════════════════════════════════════════════════════════════════════════

    def get_today_stats(self) -> Dict:
        """Get statistics for today"""
        today = datetime.now().date()

        # Total uploads today
        self.cursor.execute('''
            SELECT
                COUNT(*) as total,
                SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END) as successful,
                SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) as failed,
                AVG(upload_duration) as avg_duration
            FROM uploads
            WHERE DATE(timestamp) = ?
        ''', (today,))
        upload_stats = dict(self.cursor.fetchone())

        # Active devices and accounts
        self.cursor.execute('SELECT COUNT(*) FROM devices WHERE is_connected = 1')
        active_devices = self.cursor.fetchone()[0]

        self.cursor.execute('SELECT COUNT(*) FROM accounts WHERE uploads_today > 0')
        active_accounts = self.cursor.fetchone()[0]

        return {
            "date": str(today),
            "total_uploads": upload_stats["total"] or 0,
            "successful_uploads": upload_stats["successful"] or 0,
            "failed_uploads": upload_stats["failed"] or 0,
            "success_rate": (upload_stats["successful"] / upload_stats["total"] * 100)
                           if upload_stats["total"] else 0,
            "avg_duration": upload_stats["avg_duration"] or 0,
            "active_devices": active_devices,
            "active_accounts": active_accounts,
        }

    def get_stats_by_date_range(self, start_date: str, end_date: str) -> List[Dict]:
        """Get statistics for a date range"""
        self.cursor.execute('''
            SELECT
                DATE(timestamp) as date,
                COUNT(*) as total,
                SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END) as successful,
                SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) as failed
            FROM uploads
            WHERE DATE(timestamp) BETWEEN ? AND ?
            GROUP BY DATE(timestamp)
            ORDER BY date DESC
        ''', (start_date, end_date))
        return [dict(row) for row in self.cursor.fetchall()]

    def get_device_performance(self) -> List[Dict]:
        """Get performance metrics for all devices"""
        self.cursor.execute('''
            SELECT
                d.device_id,
                d.device_name,
                d.total_uploads,
                d.successful_uploads,
                d.failed_uploads,
                CASE
                    WHEN d.total_uploads > 0
                    THEN (d.successful_uploads * 100.0 / d.total_uploads)
                    ELSE 0
                END as success_rate,
                COUNT(CASE WHEN DATE(u.timestamp) = DATE('now') THEN 1 END) as uploads_today
            FROM devices d
            LEFT JOIN uploads u ON d.device_id = u.device_id
            GROUP BY d.device_id
            ORDER BY d.total_uploads DESC
        ''')
        return [dict(row) for row in self.cursor.fetchall()]

    # ═══════════════════════════════════════════════════════════════════════════
    # ACTIVITY LOGGING
    # ═══════════════════════════════════════════════════════════════════════════

    def log_activity(self, level: str, event_type: str, message: str,
                     device_id: str = None, account_name: str = None,
                     metadata: dict = None):
        """Log system activity"""
        self.cursor.execute('''
            INSERT INTO activity_log (
                level, device_id, account_name, event_type, message, metadata
            ) VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            level,
            device_id,
            account_name,
            event_type,
            message,
            json.dumps(metadata) if metadata else None
        ))
        self.conn.commit()

    def get_recent_activity(self, limit: int = 100) -> List[Dict]:
        """Get recent activity logs"""
        self.cursor.execute('''
            SELECT * FROM activity_log
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (limit,))
        return [dict(row) for row in self.cursor.fetchall()]

    # ═══════════════════════════════════════════════════════════════════════════
    # UTILITY METHODS
    # ═══════════════════════════════════════════════════════════════════════════

    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()

    def __enter__(self):
        """Context manager entry"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()


if __name__ == "__main__":
    # Test database functionality
    print("🗄️  Testing Database...")

    with Database() as db:
        # Test logging an upload
        upload_id = db.log_upload(
            device_id="device1",
            account_name="account1",
            video_path="/path/to/video.mp4",
            caption="Test upload",
            status="success",
            upload_duration=45.5
        )
        print(f"✅ Logged upload with ID: {upload_id}")

        # Test getting today's stats
        stats = db.get_today_stats()
        print(f"📊 Today's Stats: {stats}")

        # Test device stats
        db.update_device_status("device1", "active", is_connected=True)
        db.increment_device_stats("device1", success=True)
        device_stats = db.get_device_stats("device1")
        print(f"📱 Device Stats: {device_stats}")

    print("✅ Database test completed!")
