"""
TikTok Automation - Web Dashboard
Flask server with real-time WebSocket updates
"""

import threading
import time
from datetime import datetime, timedelta
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import config
from main import TikTokAutomationSystem
from database import Database
from logger import logger


# ═══════════════════════════════════════════════════════════════════════════════
# FLASK APP INITIALIZATION
# ═══════════════════════════════════════════════════════════════════════════════

app = Flask(__name__)
app.config['SECRET_KEY'] = config.DASHBOARD_CONFIG["secret_key"]

# Enable CORS for API requests
CORS(app)

# Initialize SocketIO for real-time updates
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Global automation system instance
automation_system = None


# ═══════════════════════════════════════════════════════════════════════════════
# WEB ROUTES
# ═══════════════════════════════════════════════════════════════════════════════

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')


@app.route('/api/status')
def api_status():
    """Get overall system status"""
    if automation_system:
        status = automation_system.get_system_status()
        return jsonify(status)
    return jsonify({"error": "System not initialized"}), 503


@app.route('/api/devices')
def api_devices():
    """Get all devices with their statistics"""
    db = Database()
    devices = db.get_all_devices()
    db.close()

    # Enrich with config data
    enriched_devices = []
    for device in devices:
        device_id = device["device_id"]
        device_config = config.DEVICES.get(device_id, {})

        enriched_devices.append({
            **device,
            "name": device_config.get("name", "Unknown"),
            "model": device_config.get("model", "Unknown"),
            "max_uploads_per_day": device_config.get("max_uploads_per_day", 0),
            "account_count": len(device_config.get("accounts", []))
        })

    return jsonify(enriched_devices)


@app.route('/api/devices/<device_id>')
def api_device_detail(device_id):
    """Get detailed info for a specific device"""
    db = Database()
    device = db.get_device_stats(device_id)
    db.close()

    if not device:
        return jsonify({"error": "Device not found"}), 404

    # Enrich with config
    device_config = config.DEVICES.get(device_id, {})
    device.update({
        "name": device_config.get("name", "Unknown"),
        "accounts": device_config.get("accounts", []),
    })

    return jsonify(device)


@app.route('/api/accounts')
def api_accounts():
    """Get all accounts with their statistics"""
    db = Database()
    accounts = db.get_all_accounts()
    db.close()
    return jsonify(accounts)


@app.route('/api/accounts/<account_name>')
def api_account_detail(account_name):
    """Get detailed info for a specific account"""
    db = Database()
    account = db.get_account_stats(account_name)
    db.close()

    if not account:
        return jsonify({"error": "Account not found"}), 404

    return jsonify(account)


@app.route('/api/uploads/recent')
def api_recent_uploads():
    """Get recent uploads"""
    limit = request.args.get('limit', 50, type=int)

    db = Database()
    uploads = db.get_recent_uploads(limit=limit)
    db.close()

    return jsonify(uploads)


@app.route('/api/stats/today')
def api_stats_today():
    """Get today's statistics"""
    db = Database()
    stats = db.get_today_stats()
    db.close()
    return jsonify(stats)


@app.route('/api/stats/range')
def api_stats_range():
    """Get statistics for a date range"""
    start_date = request.args.get('start', (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'))
    end_date = request.args.get('end', datetime.now().strftime('%Y-%m-%d'))

    db = Database()
    stats = db.get_stats_by_date_range(start_date, end_date)
    db.close()

    return jsonify(stats)


@app.route('/api/stats/devices')
def api_device_performance():
    """Get performance metrics for all devices"""
    db = Database()
    performance = db.get_device_performance()
    db.close()
    return jsonify(performance)


@app.route('/api/activity/recent')
def api_recent_activity():
    """Get recent activity logs"""
    limit = request.args.get('limit', 100, type=int)

    db = Database()
    activity = db.get_recent_activity(limit=limit)
    db.close()

    return jsonify(activity)


# ═══════════════════════════════════════════════════════════════════════════════
# WEBSOCKET EVENTS
# ═══════════════════════════════════════════════════════════════════════════════

@socketio.on('connect')
def handle_connect():
    """Client connected to WebSocket"""
    logger.info(f"Client connected: {request.sid}")
    emit('connected', {'message': 'Connected to TikTok Automation Dashboard'})

    # Send initial data
    if automation_system:
        status = automation_system.get_system_status()
        emit('status_update', status)


@socketio.on('disconnect')
def handle_disconnect():
    """Client disconnected from WebSocket"""
    logger.info(f"Client disconnected: {request.sid}")


@socketio.on('request_status')
def handle_request_status():
    """Client requests status update"""
    if automation_system:
        status = automation_system.get_system_status()
        emit('status_update', status)


@socketio.on('start_system')
def handle_start_system():
    """Start automation system"""
    global automation_system

    if automation_system and automation_system.running:
        emit('error', {'message': 'System is already running'})
        return

    try:
        automation_system = TikTokAutomationSystem()
        # Start in a separate thread
        thread = threading.Thread(target=automation_system.start, daemon=True)
        thread.start()

        emit('success', {'message': 'System started successfully'})
        logger.info("System started via dashboard")

    except Exception as e:
        emit('error', {'message': f'Failed to start system: {str(e)}'})
        logger.error(f"Failed to start system: {e}", exc_info=True)


@socketio.on('stop_system')
def handle_stop_system():
    """Stop automation system"""
    if automation_system:
        try:
            automation_system.stop()
            emit('success', {'message': 'System stopped successfully'})
            logger.info("System stopped via dashboard")

        except Exception as e:
            emit('error', {'message': f'Failed to stop system: {str(e)}'})
            logger.error(f"Failed to stop system: {e}", exc_info=True)
    else:
        emit('error', {'message': 'System is not running'})


# ═══════════════════════════════════════════════════════════════════════════════
# REAL-TIME UPDATE BROADCASTER
# ═══════════════════════════════════════════════════════════════════════════════

def broadcast_updates():
    """Background thread to broadcast real-time updates to all connected clients"""
    while True:
        time.sleep(config.DASHBOARD_CONFIG["update_interval"])

        try:
            # Get current stats
            db = Database()
            stats = db.get_today_stats()
            recent_uploads = db.get_recent_uploads(limit=20)
            devices = db.get_all_devices()
            db.close()

            # Broadcast to all connected clients
            socketio.emit('stats_update', stats)
            socketio.emit('uploads_update', recent_uploads)
            socketio.emit('devices_update', devices)

        except Exception as e:
            logger.error(f"Broadcast error: {e}", exc_info=True)


# ═══════════════════════════════════════════════════════════════════════════════
# APPLICATION STARTUP
# ═══════════════════════════════════════════════════════════════════════════════

def run_dashboard():
    """Start the dashboard server with automation system"""
    global automation_system

    logger.info("=" * 80)
    logger.info("🌐 Starting TikTok Automation Dashboard")
    logger.info(f"📍 Dashboard URL: http://{config.DASHBOARD_CONFIG['host']}:{config.DASHBOARD_CONFIG['port']}")
    logger.info("=" * 80)

    # Start automation system
    automation_system = TikTokAutomationSystem()

    # Start automation in background thread
    automation_thread = threading.Thread(
        target=automation_system.start,
        daemon=True,
        name="AutomationSystem"
    )
    automation_thread.start()

    # Start broadcast thread
    broadcast_thread = threading.Thread(
        target=broadcast_updates,
        daemon=True,
        name="BroadcastUpdates"
    )
    broadcast_thread.start()

    # Start Flask server with SocketIO
    try:
        socketio.run(
            app,
            host=config.DASHBOARD_CONFIG["host"],
            port=config.DASHBOARD_CONFIG["port"],
            debug=config.DASHBOARD_CONFIG["debug"],
            use_reloader=False  # Disable reloader to prevent double startup
        )
    except KeyboardInterrupt:
        logger.info("Keyboard interrupt received, shutting down...")
        automation_system.stop()
    finally:
        logger.info("Dashboard stopped")


# ═══════════════════════════════════════════════════════════════════════════════
# DEVELOPMENT MODE
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == '__main__':
    # Run dashboard directly (for development/testing)
    run_dashboard()
