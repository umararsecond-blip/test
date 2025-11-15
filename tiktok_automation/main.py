"""
TikTok Automation - Main Orchestrator
Coordinates multi-device, multi-account upload automation
"""

import threading
import time
import signal
import sys
from datetime import datetime
from typing import Dict, List
import config
from device_controller import DeviceController, DeviceManager
from tiktok_uploader import TikTokUploader
from database import Database
from logger import logger


class TikTokAutomationSystem:
    """Main orchestrator for TikTok automation across multiple devices"""

    def __init__(self):
        self.running = False
        self.device_manager = DeviceManager()
        self.database = Database()
        self.uploaders: Dict[str, TikTokUploader] = {}
        self.upload_threads: Dict[str, threading.Thread] = {}

        # Statistics
        self.total_uploads_today = 0
        self.successful_uploads_today = 0
        self.failed_uploads_today = 0

        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    def _signal_handler(self, sig, frame):
        """Handle shutdown signals"""
        logger.info("Shutdown signal received, stopping gracefully...")
        self.stop()
        sys.exit(0)

    # ═══════════════════════════════════════════════════════════════════════════
    # INITIALIZATION
    # ═══════════════════════════════════════════════════════════════════════════

    def initialize(self) -> bool:
        """Initialize all devices and uploaders"""
        logger.log_system_start()

        connected_devices = self.device_manager.get_connected_devices()

        if not connected_devices:
            logger.error("No devices connected! Please connect devices via USB and enable ADB.")
            return False

        logger.info(f"Connected devices: {', '.join(connected_devices)}")

        # Initialize uploaders for each device
        for device_id in connected_devices:
            try:
                device_controller = self.device_manager.get_device(device_id)

                if device_controller:
                    uploader = TikTokUploader(
                        device_controller=device_controller,
                        device_id=device_id,
                        database=self.database
                    )
                    self.uploaders[device_id] = uploader

                    # Update device status in database
                    self.database.update_device_status(
                        device_id,
                        status="idle",
                        is_connected=True
                    )

                    logger.info(f"Initialized uploader for {device_id}")

            except Exception as e:
                logger.error(f"Failed to initialize {device_id}: {e}", exc_info=True)

        if not self.uploaders:
            logger.error("No uploaders initialized!")
            return False

        logger.info(f"✅ System initialized with {len(self.uploaders)} device(s)")
        return True

    # ═══════════════════════════════════════════════════════════════════════════
    # UPLOAD ORCHESTRATION
    # ═══════════════════════════════════════════════════════════════════════════

    def start(self):
        """Start the automation system"""
        if not self.initialize():
            logger.error("Initialization failed, cannot start")
            return

        self.running = True
        logger.info("🚀 Starting TikTok automation system...")

        # Start upload threads for each device
        for device_id, uploader in self.uploaders.items():
            thread = threading.Thread(
                target=self._device_upload_worker,
                args=(device_id, uploader),
                daemon=True,
                name=f"Device-{device_id}"
            )
            thread.start()
            self.upload_threads[device_id] = thread
            logger.info(f"Started upload worker for {device_id}")

        # Start statistics reporting thread
        stats_thread = threading.Thread(
            target=self._statistics_worker,
            daemon=True,
            name="Statistics"
        )
        stats_thread.start()

        logger.info("✅ All workers started, system is running")

        # Keep main thread alive
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("Keyboard interrupt received")
            self.stop()

    def stop(self):
        """Stop the automation system"""
        logger.info("Stopping automation system...")
        self.running = False

        # Wait for all upload threads to finish
        for device_id, thread in self.upload_threads.items():
            if thread.is_alive():
                logger.info(f"Waiting for {device_id} to finish...")
                thread.join(timeout=10)

        # Update device statuses
        for device_id in self.uploaders.keys():
            self.database.update_device_status(device_id, status="stopped", is_connected=False)

        # Log final statistics
        stats = self.database.get_today_stats()
        logger.log_statistics(stats)
        logger.log_system_stop()

        # Close database
        self.database.close()

    # ═══════════════════════════════════════════════════════════════════════════
    # WORKER THREADS
    # ═══════════════════════════════════════════════════════════════════════════

    def _device_upload_worker(self, device_id: str, uploader: TikTokUploader):
        """Worker thread for processing uploads on a single device"""
        device_config = config.DEVICES[device_id]
        accounts = device_config["accounts"]

        logger.info(
            f"Worker started for {device_id} with {len(accounts)} accounts",
            device_id=device_id
        )

        while self.running:
            try:
                # Process each account's upload queue
                for account_name in accounts:
                    if not self.running:
                        break

                    # Check if upload queue exists
                    queue_file = config.get_upload_queue_path(account_name)

                    if queue_file.exists():
                        logger.info(
                            f"Processing upload queue",
                            device_id=device_id,
                            account=account_name
                        )

                        # Update status
                        self.database.update_device_status(
                            device_id,
                            status="uploading",
                            current_account=account_name
                        )
                        self.database.update_account_status(
                            account_name,
                            device_id,
                            status="uploading"
                        )

                        # Process queue
                        results = uploader.process_upload_queue(account_name)

                        # Update statistics
                        self.successful_uploads_today += results["successful"]
                        self.failed_uploads_today += results["failed"]
                        self.total_uploads_today += results["total"]

                        logger.info(
                            f"Queue processed: {results['successful']}/{results['total']} successful",
                            device_id=device_id,
                            account=account_name
                        )

                        # Update status
                        self.database.update_account_status(
                            account_name,
                            device_id,
                            status="idle"
                        )

                # Set device to idle
                self.database.update_device_status(device_id, status="idle")

                # Wait before checking again
                logger.debug(f"No queues found, waiting...", device_id=device_id)
                time.sleep(30)  # Check every 30 seconds

            except Exception as e:
                logger.error(
                    f"Worker error: {e}",
                    device_id=device_id,
                    exc_info=True
                )
                time.sleep(60)  # Wait longer after error

        logger.info(f"Worker stopped", device_id=device_id)

    def _statistics_worker(self):
        """Worker thread for periodic statistics logging"""
        while self.running:
            time.sleep(300)  # Every 5 minutes

            if not self.running:
                break

            try:
                stats = self.database.get_today_stats()
                logger.log_statistics(stats)

            except Exception as e:
                logger.error(f"Statistics worker error: {e}", exc_info=True)

    # ═══════════════════════════════════════════════════════════════════════════
    # STATUS & MONITORING
    # ═══════════════════════════════════════════════════════════════════════════

    def get_system_status(self) -> Dict:
        """Get current system status"""
        stats = self.database.get_today_stats()

        return {
            "running": self.running,
            "connected_devices": len(self.uploaders),
            "total_devices": len(config.DEVICES),
            "stats": stats,
            "devices": {
                device_id: uploader.get_status()
                for device_id, uploader in self.uploaders.items()
            }
        }

    def get_device_status(self, device_id: str) -> Dict:
        """Get status for a specific device"""
        if device_id in self.uploaders:
            return self.uploaders[device_id].get_status()
        return None


# ═══════════════════════════════════════════════════════════════════════════════
# STANDALONE MODE
# ═══════════════════════════════════════════════════════════════════════════════

def run_standalone():
    """Run automation system in standalone mode (no dashboard)"""
    system = TikTokAutomationSystem()

    try:
        system.start()
    except KeyboardInterrupt:
        logger.info("Keyboard interrupt received")
    finally:
        system.stop()


# ═══════════════════════════════════════════════════════════════════════════════
# ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="TikTok Automation System")
    parser.add_argument(
        "--mode",
        choices=["standalone", "dashboard"],
        default="dashboard",
        help="Run mode: standalone (automation only) or dashboard (with web UI)"
    )
    parser.add_argument(
        "--validate",
        action="store_true",
        help="Validate configuration and exit"
    )

    args = parser.parse_args()

    # Validate configuration
    if args.validate:
        issues = config.validate_config()
        if issues:
            print("❌ Configuration Issues:")
            for issue in issues:
                print(f"   - {issue}")
            sys.exit(1)
        else:
            print("✅ Configuration is valid")
            sys.exit(0)

    # Run in selected mode
    if args.mode == "standalone":
        logger.info("Running in standalone mode (no dashboard)")
        run_standalone()
    else:
        logger.info("Running in dashboard mode (with web UI)")
        # Import and run dashboard
        from dashboard import run_dashboard
        run_dashboard()
