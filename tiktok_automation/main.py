"""
Main Orchestrator - TikTok Automation System
Manages multiple devices, accounts, and upload queues
"""

import threading
import time
import csv
from pathlib import Path
from typing import Dict, List
from datetime import datetime
import config
from device_controller import DeviceController, list_connected_devices
from tiktok_uploader import TikTokUploader
from logger import logger
from database import db


class UploadTask:
    """Represents a single upload task"""

    def __init__(self, device_id: str, account_id: str, video_path: str,
                 caption: str = None, hashtags: str = None):
        self.device_id = device_id
        self.account_id = account_id
        self.video_path = video_path
        self.caption = caption
        self.hashtags = hashtags
        self.status = "pending"
        self.upload_id = None
        self.error = None


class DeviceWorker:
    """Worker thread for a single device"""

    def __init__(self, device_id: str, device_config: Dict):
        self.device_id = device_id
        self.device_config = device_config
        self.controller = None
        self.uploader = None
        self.current_account = None
        self.running = False
        self.thread = None
        self.task_queue = []
        self.status = "idle"

    def start(self):
        """Start the worker thread"""
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
        logger.info(f"Started worker for {self.device_id}")

    def stop(self):
        """Stop the worker thread"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        logger.info(f"Stopped worker for {self.device_id}")

    def add_task(self, task: UploadTask):
        """Add task to queue"""
        self.task_queue.append(task)

    def _run(self):
        """Main worker loop"""
        logger.info(f"Worker thread started for {self.device_id}")

        # Initialize device controller
        try:
            serial = self.device_config['serial']
            self.controller = DeviceController(serial)

            if not self.controller.check_connection():
                logger.error(f"Device {self.device_id} not connected")
                self.status = "disconnected"
                return

            self.uploader = TikTokUploader(self.controller)

            # Prepare device
            if not self.uploader.prepare_for_upload():
                logger.error(f"Failed to prepare {self.device_id}")
                self.status = "error"
                return

            self.status = "ready"

            # Update device in database
            db.upsert_device(
                self.device_id,
                self.device_config['name'],
                self.device_config['serial'],
                self.device_config['model'],
                'active'
            )

        except Exception as e:
            logger.error(f"Failed to initialize {self.device_id}: {e}")
            self.status = "error"
            return

        # Process tasks
        while self.running:
            if self.task_queue:
                task = self.task_queue.pop(0)
                self._process_task(task)
            else:
                self.status = "idle"
                time.sleep(1)

    def _process_task(self, task: UploadTask):
        """Process a single upload task"""
        self.status = "uploading"

        video_name = Path(task.video_path).name

        # Log upload start in database
        task.upload_id = db.log_upload(
            device_id=task.device_id,
            account_id=task.account_id,
            video_path=task.video_path,
            video_name=video_name,
            caption=task.caption,
            hashtags=task.hashtags,
            status="uploading"
        )

        # Switch account if needed
        if self.current_account != task.account_id:
            logger.info(f"Switching to account {task.account_id}")
            # TODO: Implement account switching logic
            # For now, we assume account is already active
            self.current_account = task.account_id

        # Upload video
        start_time = time.time()
        success = self.uploader.upload_video(
            task.video_path,
            task.caption,
            task.hashtags
        )
        duration = time.time() - start_time

        # Update task status
        if success:
            task.status = "success"
            db.update_upload_status(task.upload_id, "success", duration)
            db.update_device_stats(task.device_id, success=True)
            db.update_account_stats(task.account_id, success=True)
        else:
            task.status = "failed"
            task.error = "Upload failed"
            db.update_upload_status(task.upload_id, "failed", duration, task.error)
            db.update_device_stats(task.device_id, success=False)
            db.update_account_stats(task.account_id, success=False)

        self.status = "idle"


class AutomationOrchestrator:
    """Main orchestrator for the automation system"""

    def __init__(self):
        self.workers: Dict[str, DeviceWorker] = {}
        self.running = False
        self.stats_thread = None

        # Initialize database with devices and accounts
        self._init_database()

    def _init_database(self):
        """Initialize database with devices and accounts from config"""
        logger.info("Initializing database...")

        # Add devices
        for device_id, device_config in config.DEVICES.items():
            db.upsert_device(
                device_id,
                device_config['name'],
                device_config['serial'],
                device_config['model'],
                device_config['status']
            )

        # Add accounts
        for account_id, account_config in config.ACCOUNTS.items():
            db.upsert_account(
                account_id,
                account_config['username'],
                account_config['device'],
                account_config['status'],
                account_config['daily_limit']
            )

        logger.info("Database initialized successfully")

    def start(self):
        """Start the orchestrator"""
        logger.print_banner()
        logger.info("Starting TikTok Automation System...")

        self.running = True

        # Detect connected devices
        connected = list_connected_devices()
        logger.info(f"Found {len(connected)} connected device(s)")

        # Start workers for connected devices
        for device_id, device_config in config.DEVICES.items():
            if device_config['serial'] in connected:
                worker = DeviceWorker(device_id, device_config)
                worker.start()
                self.workers[device_id] = worker
                logger.device_connected(device_id, device_config['name'])
            else:
                logger.warning(
                    f"Device {device_id} ({device_config['name']}) not connected"
                )

        # Start statistics update thread
        self.stats_thread = threading.Thread(target=self._update_stats_loop, daemon=True)
        self.stats_thread.start()

        logger.print_summary(
            len(self.workers),
            len(config.ACCOUNTS),
            0  # Will be updated when loading upload queue
        )

    def stop(self):
        """Stop the orchestrator"""
        logger.info("Stopping automation system...")

        self.running = False

        # Stop all workers
        for worker in self.workers.values():
            worker.stop()

        logger.info("All workers stopped")

    def _update_stats_loop(self):
        """Periodically update statistics"""
        while self.running:
            db.update_daily_stats()
            time.sleep(60)  # Update every minute

    # ════════════════════════════════════════════════════════════════════════════
    # UPLOAD QUEUE MANAGEMENT
    # ════════════════════════════════════════════════════════════════════════════

    def load_upload_queue_from_csv(self, csv_path: str) -> int:
        """
        Load upload queue from CSV file

        CSV Format:
        device_id,account_id,video_path,caption,hashtags

        Returns:
            int: Number of tasks loaded
        """
        logger.info(f"Loading upload queue from {csv_path}")

        tasks_loaded = 0

        try:
            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)

                for row in reader:
                    device_id = row['device_id']
                    account_id = row['account_id']
                    video_path = row['video_path']
                    caption = row.get('caption', None)
                    hashtags = row.get('hashtags', None)

                    # Verify device is available
                    if device_id not in self.workers:
                        logger.warning(f"Device {device_id} not available, skipping task")
                        continue

                    # Check if account can upload (daily limit)
                    if not db.can_upload(account_id):
                        logger.warning(f"Account {account_id} reached daily limit, skipping")
                        continue

                    # Create task
                    task = UploadTask(device_id, account_id, video_path, caption, hashtags)

                    # Add to worker queue
                    self.workers[device_id].add_task(task)
                    tasks_loaded += 1

            logger.info(f"Loaded {tasks_loaded} tasks from queue")
            return tasks_loaded

        except Exception as e:
            logger.error(f"Failed to load upload queue: {e}")
            return 0

    def create_sample_upload_queue(self, output_path: str = "data/upload_queue.csv"):
        """Create a sample upload queue CSV"""
        output_path = Path(output_path)
        output_path.parent.mkdir(exist_ok=True)

        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(
                f,
                fieldnames=['device_id', 'account_id', 'video_path', 'caption', 'hashtags']
            )
            writer.writeheader()

            # Generate sample tasks
            for i in range(1, 401):  # 400 uploads
                device_num = ((i - 1) % 10) + 1
                account_num = ((i - 1) % 100) + 1

                writer.writerow({
                    'device_id': f'device{device_num}',
                    'account_id': f'account{account_num}',
                    'video_path': f'videos/video_{i:03d}.mp4',
                    'caption': f'Amazing video {i}! 🔥',
                    'hashtags': '#fyp #viral #trending'
                })

        logger.info(f"Sample upload queue created: {output_path}")

    # ════════════════════════════════════════════════════════════════════════════
    # STATUS & MONITORING
    # ════════════════════════════════════════════════════════════════════════════

    def get_status(self) -> Dict:
        """Get current system status"""
        return {
            'running': self.running,
            'workers': {
                device_id: {
                    'status': worker.status,
                    'queue_size': len(worker.task_queue),
                    'current_account': worker.current_account
                }
                for device_id, worker in self.workers.items()
            },
            'today_stats': db.get_today_stats(),
        }

    def print_status(self):
        """Print current status to console"""
        status = self.get_status()

        print("\n" + "=" * 80)
        print("SYSTEM STATUS")
        print("=" * 80)

        print(f"Running: {status['running']}")
        print(f"Active Workers: {len(status['workers'])}")

        print("\nDevices:")
        for device_id, worker_status in status['workers'].items():
            print(f"  {device_id}:")
            print(f"    Status: {worker_status['status']}")
            print(f"    Queue: {worker_status['queue_size']} tasks")
            print(f"    Account: {worker_status['current_account']}")

        print("\nToday's Stats:")
        today = status['today_stats']
        if today:
            print(f"  Total Uploads: {today.get('total_uploads', 0)}")
            print(f"  Successful: {today.get('successful_uploads', 0)}")
            print(f"  Failed: {today.get('failed_uploads', 0)}")
            print(f"  Success Rate: {today.get('success_rate', 0):.1f}%")

        print("=" * 80 + "\n")


# ════════════════════════════════════════════════════════════════════════════════
# MAIN ENTRY POINT
# ════════════════════════════════════════════════════════════════════════════════

def main():
    """Main entry point"""
    orchestrator = AutomationOrchestrator()

    try:
        # Start the system
        orchestrator.start()

        # Create sample upload queue (if needed)
        queue_file = config.DATA_DIR / "upload_queue.csv"
        if not queue_file.exists():
            logger.info("Creating sample upload queue...")
            orchestrator.create_sample_upload_queue(str(queue_file))

        # Load upload queue
        orchestrator.load_upload_queue_from_csv(str(queue_file))

        # Keep running and print status periodically
        while True:
            time.sleep(30)
            orchestrator.print_status()

    except KeyboardInterrupt:
        logger.info("\nShutdown requested by user")
    except Exception as e:
        logger.critical(f"Fatal error: {e}")
    finally:
        orchestrator.stop()
        logger.info("System stopped")


if __name__ == "__main__":
    main()
