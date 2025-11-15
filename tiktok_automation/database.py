"""
Database Management - SQLite
Stores upload statistics, logs, and performance metrics
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
import config


class Database:
    """SQLite database manager for TikTok automation"""

    def __init__(self, db_path: str = None):
        """Initialize database connection"""
        self.db_path = db_path or config.DATABASE_PATH
        self.connection = None
        self.cursor = None
        self.connect()
        self.create_tables()

    def connect(self):
        """Establish database connection"""
        self.connection = sqlite3.connect(
            self.db_path,
            check_same_thread=False,
            detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES
        )
        self.connection.row_factory = sqlite3.Row  # Access columns by name
        self.cursor = self.connection.cursor()

    def create_tables(self):
        """Create all necessary tables"""

        # Uploads table - stores every upload attempt
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS uploads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                device_id TEXT NOT NULL,
                account_id TEXT NOT NULL,
                video_path TEXT NOT NULL,
                video_name TEXT NOT NULL,
                caption TEXT,
                hashtags TEXT,
                status TEXT NOT NULL,
                upload_duration REAL,
                error_message TEXT,
                retry_count INTEGER DEFAULT 0,
                metadata TEXT
            )
        """)

        # Devices table - stores device information
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS devices (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                serial TEXT NOT NULL,
                model TEXT NOT NULL,
                status TEXT DEFAULT 'active',
                total_uploads INTEGER DEFAULT 0,
                successful_uploads INTEGER DEFAULT 0,
                failed_uploads INTEGER DEFAULT 0,
                last_active TIMESTAMP,
                metadata TEXT
            )
        """)

        # Accounts table - stores account information
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS accounts (
                id TEXT PRIMARY KEY,
                username TEXT NOT NULL,
                device_id TEXT NOT NULL,
                status TEXT DEFAULT 'active',
                total_uploads INTEGER DEFAULT 0,
                successful_uploads INTEGER DEFAULT 0,
                failed_uploads INTEGER DEFAULT 0,
                today_uploads INTEGER DEFAULT 0,
                daily_limit INTEGER DEFAULT 4,
                last_upload TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                metadata TEXT,
                FOREIGN KEY (device_id) REFERENCES devices(id)
            )
        """)

        # Statistics table - stores aggregated statistics
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS statistics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE NOT NULL,
                total_uploads INTEGER DEFAULT 0,
                successful_uploads INTEGER DEFAULT 0,
                failed_uploads INTEGER DEFAULT 0,
                active_devices INTEGER DEFAULT 0,
                active_accounts INTEGER DEFAULT 0,
                avg_upload_time REAL,
                success_rate REAL,
                metadata TEXT,
                UNIQUE(date)
            )
        """)

        # Logs table - stores system logs
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                level TEXT NOT NULL,
                source TEXT NOT NULL,
                message TEXT NOT NULL,
                metadata TEXT
            )
        """)

        # Performance metrics table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS performance_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                metric_type TEXT NOT NULL,
                metric_value REAL NOT NULL,
                device_id TEXT,
                account_id TEXT,
                metadata TEXT
            )
        """)

        self.connection.commit()

    # ════════════════════════════════════════════════════════════════════════════
    # UPLOAD OPERATIONS
    # ════════════════════════════════════════════════════════════════════════════

    def log_upload(self, device_id: str, account_id: str, video_path: str,
                   video_name: str, caption: str = None, hashtags: str = None,
                   status: str = "pending", upload_duration: float = None,
                   error_message: str = None, retry_count: int = 0,
                   metadata: Dict = None) -> int:
        """Log an upload attempt"""
        self.cursor.execute("""
            INSERT INTO uploads (
                device_id, account_id, video_path, video_name, caption,
                hashtags, status, upload_duration, error_message,
                retry_count, metadata
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            device_id, account_id, video_path, video_name, caption,
            hashtags, status, upload_duration, error_message,
            retry_count, json.dumps(metadata) if metadata else None
        ))
        self.connection.commit()
        return self.cursor.lastrowid

    def update_upload_status(self, upload_id: int, status: str,
                            upload_duration: float = None,
                            error_message: str = None):
        """Update upload status"""
        self.cursor.execute("""
            UPDATE uploads
            SET status = ?, upload_duration = ?, error_message = ?
            WHERE id = ?
        """, (status, upload_duration, error_message, upload_id))
        self.connection.commit()

    def get_uploads(self, limit: int = 100, offset: int = 0,
                   device_id: str = None, account_id: str = None,
                   status: str = None, date_from: str = None) -> List[Dict]:
        """Get uploads with filters"""
        query = "SELECT * FROM uploads WHERE 1=1"
        params = []

        if device_id:
            query += " AND device_id = ?"
            params.append(device_id)
        if account_id:
            query += " AND account_id = ?"
            params.append(account_id)
        if status:
            query += " AND status = ?"
            params.append(status)
        if date_from:
            query += " AND DATE(timestamp) >= ?"
            params.append(date_from)

        query += " ORDER BY timestamp DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])

        self.cursor.execute(query, params)
        return [dict(row) for row in self.cursor.fetchall()]

    # ════════════════════════════════════════════════════════════════════════════
    # DEVICE OPERATIONS
    # ════════════════════════════════════════════════════════════════════════════

    def upsert_device(self, device_id: str, name: str, serial: str,
                     model: str, status: str = "active", metadata: Dict = None):
        """Insert or update device"""
        self.cursor.execute("""
            INSERT INTO devices (id, name, serial, model, status, metadata)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                name = excluded.name,
                serial = excluded.serial,
                model = excluded.model,
                status = excluded.status,
                metadata = excluded.metadata
        """, (device_id, name, serial, model, status,
              json.dumps(metadata) if metadata else None))
        self.connection.commit()

    def update_device_stats(self, device_id: str, success: bool = True):
        """Update device upload statistics"""
        if success:
            self.cursor.execute("""
                UPDATE devices
                SET total_uploads = total_uploads + 1,
                    successful_uploads = successful_uploads + 1,
                    last_active = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (device_id,))
        else:
            self.cursor.execute("""
                UPDATE devices
                SET total_uploads = total_uploads + 1,
                    failed_uploads = failed_uploads + 1,
                    last_active = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (device_id,))
        self.connection.commit()

    def get_devices(self, status: str = None) -> List[Dict]:
        """Get all devices"""
        if status:
            self.cursor.execute(
                "SELECT * FROM devices WHERE status = ? ORDER BY id",
                (status,)
            )
        else:
            self.cursor.execute("SELECT * FROM devices ORDER BY id")
        return [dict(row) for row in self.cursor.fetchall()]

    def get_device_stats(self, device_id: str) -> Optional[Dict]:
        """Get statistics for a specific device"""
        self.cursor.execute("SELECT * FROM devices WHERE id = ?", (device_id,))
        row = self.cursor.fetchone()
        return dict(row) if row else None

    # ════════════════════════════════════════════════════════════════════════════
    # ACCOUNT OPERATIONS
    # ════════════════════════════════════════════════════════════════════════════

    def upsert_account(self, account_id: str, username: str, device_id: str,
                      status: str = "active", daily_limit: int = 4,
                      metadata: Dict = None):
        """Insert or update account"""
        self.cursor.execute("""
            INSERT INTO accounts (id, username, device_id, status, daily_limit, metadata)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                username = excluded.username,
                device_id = excluded.device_id,
                status = excluded.status,
                daily_limit = excluded.daily_limit,
                metadata = excluded.metadata
        """, (account_id, username, device_id, status, daily_limit,
              json.dumps(metadata) if metadata else None))
        self.connection.commit()

    def update_account_stats(self, account_id: str, success: bool = True):
        """Update account upload statistics"""
        if success:
            self.cursor.execute("""
                UPDATE accounts
                SET total_uploads = total_uploads + 1,
                    successful_uploads = successful_uploads + 1,
                    today_uploads = today_uploads + 1,
                    last_upload = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (account_id,))
        else:
            self.cursor.execute("""
                UPDATE accounts
                SET total_uploads = total_uploads + 1,
                    failed_uploads = failed_uploads + 1,
                    last_upload = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (account_id,))
        self.connection.commit()

    def reset_daily_uploads(self):
        """Reset today_uploads for all accounts (run daily at midnight)"""
        self.cursor.execute("UPDATE accounts SET today_uploads = 0")
        self.connection.commit()

    def get_accounts(self, device_id: str = None, status: str = None) -> List[Dict]:
        """Get accounts with filters"""
        query = "SELECT * FROM accounts WHERE 1=1"
        params = []

        if device_id:
            query += " AND device_id = ?"
            params.append(device_id)
        if status:
            query += " AND status = ?"
            params.append(status)

        query += " ORDER BY id"
        self.cursor.execute(query, params)
        return [dict(row) for row in self.cursor.fetchall()]

    def get_account_stats(self, account_id: str) -> Optional[Dict]:
        """Get statistics for a specific account"""
        self.cursor.execute("SELECT * FROM accounts WHERE id = ?", (account_id,))
        row = self.cursor.fetchone()
        return dict(row) if row else None

    def can_upload(self, account_id: str) -> bool:
        """Check if account can upload (hasn't reached daily limit)"""
        self.cursor.execute(
            "SELECT today_uploads, daily_limit FROM accounts WHERE id = ?",
            (account_id,)
        )
        row = self.cursor.fetchone()
        if row:
            return row['today_uploads'] < row['daily_limit']
        return False

    # ════════════════════════════════════════════════════════════════════════════
    # STATISTICS OPERATIONS
    # ════════════════════════════════════════════════════════════════════════════

    def update_daily_stats(self):
        """Update daily statistics (run this periodically)"""
        today = datetime.now().date()

        # Get today's upload stats
        self.cursor.execute("""
            SELECT
                COUNT(*) as total,
                SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END) as successful,
                SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) as failed,
                AVG(CASE WHEN status = 'success' THEN upload_duration ELSE NULL END) as avg_time
            FROM uploads
            WHERE DATE(timestamp) = ?
        """, (today,))
        upload_stats = self.cursor.fetchone()

        # Get active devices count
        self.cursor.execute("""
            SELECT COUNT(*) as count
            FROM devices
            WHERE status = 'active' AND DATE(last_active) = ?
        """, (today,))
        active_devices = self.cursor.fetchone()['count']

        # Get active accounts count
        self.cursor.execute("""
            SELECT COUNT(*) as count
            FROM accounts
            WHERE status = 'active' AND DATE(last_upload) = ?
        """, (today,))
        active_accounts = self.cursor.fetchone()['count']

        # Calculate success rate
        total = upload_stats['total'] or 0
        successful = upload_stats['successful'] or 0
        success_rate = (successful / total * 100) if total > 0 else 0

        # Upsert statistics
        self.cursor.execute("""
            INSERT INTO statistics (
                date, total_uploads, successful_uploads, failed_uploads,
                active_devices, active_accounts, avg_upload_time, success_rate
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(date) DO UPDATE SET
                total_uploads = excluded.total_uploads,
                successful_uploads = excluded.successful_uploads,
                failed_uploads = excluded.failed_uploads,
                active_devices = excluded.active_devices,
                active_accounts = excluded.active_accounts,
                avg_upload_time = excluded.avg_upload_time,
                success_rate = excluded.success_rate
        """, (
            today, total, successful, upload_stats['failed'] or 0,
            active_devices, active_accounts,
            upload_stats['avg_time'], success_rate
        ))
        self.connection.commit()

    def get_statistics(self, days: int = 30) -> List[Dict]:
        """Get statistics for the last N days"""
        self.cursor.execute("""
            SELECT * FROM statistics
            WHERE date >= DATE('now', '-' || ? || ' days')
            ORDER BY date DESC
        """, (days,))
        return [dict(row) for row in self.cursor.fetchall()]

    def get_today_stats(self) -> Dict:
        """Get today's statistics"""
        today = datetime.now().date()
        self.cursor.execute(
            "SELECT * FROM statistics WHERE date = ?",
            (today,)
        )
        row = self.cursor.fetchone()
        if row:
            return dict(row)

        # If no stats for today, calculate on the fly
        self.update_daily_stats()
        self.cursor.execute(
            "SELECT * FROM statistics WHERE date = ?",
            (today,)
        )
        row = self.cursor.fetchone()
        return dict(row) if row else {}

    # ════════════════════════════════════════════════════════════════════════════
    # DASHBOARD DATA
    # ════════════════════════════════════════════════════════════════════════════

    def get_dashboard_data(self) -> Dict[str, Any]:
        """Get all data needed for the dashboard"""
        today_stats = self.get_today_stats()

        # Get recent uploads
        recent_uploads = self.get_uploads(limit=50)

        # Get active uploads (in progress)
        self.cursor.execute("""
            SELECT * FROM uploads
            WHERE status IN ('pending', 'uploading')
            ORDER BY timestamp DESC
            LIMIT 20
        """)
        active_uploads = [dict(row) for row in self.cursor.fetchall()]

        # Get devices with stats
        devices = self.get_devices()

        # Get accounts summary
        self.cursor.execute("""
            SELECT
                COUNT(*) as total,
                SUM(CASE WHEN status = 'active' THEN 1 ELSE 0 END) as active,
                SUM(today_uploads) as today_uploads
            FROM accounts
        """)
        accounts_summary = dict(self.cursor.fetchone())

        # Get upload trends (last 7 days)
        self.cursor.execute("""
            SELECT date, total_uploads, successful_uploads, failed_uploads
            FROM statistics
            WHERE date >= DATE('now', '-7 days')
            ORDER BY date ASC
        """)
        upload_trends = [dict(row) for row in self.cursor.fetchall()]

        return {
            'today_stats': today_stats,
            'recent_uploads': recent_uploads,
            'active_uploads': active_uploads,
            'devices': devices,
            'accounts_summary': accounts_summary,
            'upload_trends': upload_trends,
        }

    # ════════════════════════════════════════════════════════════════════════════
    # LOGGING
    # ════════════════════════════════════════════════════════════════════════════

    def log(self, level: str, source: str, message: str, metadata: Dict = None):
        """Add a log entry"""
        self.cursor.execute("""
            INSERT INTO logs (level, source, message, metadata)
            VALUES (?, ?, ?, ?)
        """, (level, source, message, json.dumps(metadata) if metadata else None))
        self.connection.commit()

    def get_logs(self, limit: int = 100, level: str = None) -> List[Dict]:
        """Get recent logs"""
        if level:
            self.cursor.execute("""
                SELECT * FROM logs WHERE level = ?
                ORDER BY timestamp DESC LIMIT ?
            """, (level, limit))
        else:
            self.cursor.execute("""
                SELECT * FROM logs
                ORDER BY timestamp DESC LIMIT ?
            """, (limit,))
        return [dict(row) for row in self.cursor.fetchall()]

    # ════════════════════════════════════════════════════════════════════════════
    # CLEANUP
    # ════════════════════════════════════════════════════════════════════════════

    def cleanup_old_data(self, days: int = 90):
        """Remove data older than N days"""
        self.cursor.execute("""
            DELETE FROM uploads
            WHERE timestamp < DATE('now', '-' || ? || ' days')
        """, (days,))

        self.cursor.execute("""
            DELETE FROM logs
            WHERE timestamp < DATE('now', '-' || ? || ' days')
        """, (days,))

        self.connection.commit()

    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()

    def __enter__(self):
        """Context manager entry"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()


# Initialize database on module import
db = Database()

if __name__ == "__main__":
    print("Database initialized successfully!")
    print(f"Database path: {db.db_path}")
