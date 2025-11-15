"""
Web Dashboard - Flask Server with WebSocket Support
Beautiful Apple-inspired real-time monitoring interface
"""

from flask import Flask, render_template, jsonify, request, send_from_directory
from flask_socketio import SocketIO, emit
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path
import json
import config
from database import db
from logger import logger

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = config.DASHBOARD_CONFIG['secret_key']

# Initialize SocketIO
socketio = SocketIO(app, cors_allowed_origins="*")

# Global state
dashboard_state = {
    'orchestrator': None,
    'update_thread': None,
    'clients_connected': 0
}


# ════════════════════════════════════════════════════════════════════════════════
# ROUTES
# ════════════════════════════════════════════════════════════════════════════════

@app.route('/')
def index():
    """Render main dashboard"""
    return render_template('index.html')


@app.route('/api/status')
def get_status():
    """Get current system status"""
    try:
        data = db.get_dashboard_data()
        return jsonify({
            'success': True,
            'data': data,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/devices')
def get_devices():
    """Get all devices with statistics"""
    try:
        devices = db.get_devices()

        # Enrich with real-time queue info if orchestrator is available
        if dashboard_state['orchestrator']:
            status = dashboard_state['orchestrator'].get_status()
            for device in devices:
                device_id = device['id']
                if device_id in status['workers']:
                    device['queue_size'] = status['workers'][device_id]['queue_size']
                    device['worker_status'] = status['workers'][device_id]['status']
                    device['current_account'] = status['workers'][device_id]['current_account']

        return jsonify({
            'success': True,
            'devices': devices
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/accounts')
def get_accounts():
    """Get all accounts with pagination"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        device_id = request.args.get('device_id', None)
        status = request.args.get('status', None)

        accounts = db.get_accounts(device_id=device_id, status=status)

        # Pagination
        start = (page - 1) * per_page
        end = start + per_page
        paginated = accounts[start:end]

        return jsonify({
            'success': True,
            'accounts': paginated,
            'total': len(accounts),
            'page': page,
            'per_page': per_page,
            'total_pages': (len(accounts) + per_page - 1) // per_page
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/uploads')
def get_uploads():
    """Get upload history"""
    try:
        limit = int(request.args.get('limit', 100))
        offset = int(request.args.get('offset', 0))
        device_id = request.args.get('device_id', None)
        account_id = request.args.get('account_id', None)
        status = request.args.get('status', None)

        uploads = db.get_uploads(
            limit=limit,
            offset=offset,
            device_id=device_id,
            account_id=account_id,
            status=status
        )

        return jsonify({
            'success': True,
            'uploads': uploads
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/statistics')
def get_statistics():
    """Get statistics for charts"""
    try:
        days = int(request.args.get('days', 7))
        stats = db.get_statistics(days=days)

        return jsonify({
            'success': True,
            'statistics': stats
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/today')
def get_today_stats():
    """Get today's statistics"""
    try:
        today = db.get_today_stats()

        return jsonify({
            'success': True,
            'today': today
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/logs')
def get_logs():
    """Get system logs"""
    try:
        limit = int(request.args.get('limit', 100))
        level = request.args.get('level', None)

        logs = db.get_logs(limit=limit, level=level)

        return jsonify({
            'success': True,
            'logs': logs
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# ════════════════════════════════════════════════════════════════════════════════
# WEBSOCKET EVENTS
# ════════════════════════════════════════════════════════════════════════════════

@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    dashboard_state['clients_connected'] += 1
    logger.info(f"Client connected. Total clients: {dashboard_state['clients_connected']}")

    # Send initial data
    emit('initial_data', get_dashboard_data())


@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    dashboard_state['clients_connected'] -= 1
    logger.info(f"Client disconnected. Total clients: {dashboard_state['clients_connected']}")


@socketio.on('request_update')
def handle_request_update():
    """Handle manual update request from client"""
    emit('update', get_dashboard_data())


# ════════════════════════════════════════════════════════════════════════════════
# REAL-TIME UPDATE BROADCASTER
# ════════════════════════════════════════════════════════════════════════════════

def get_dashboard_data():
    """Get all dashboard data"""
    try:
        data = db.get_dashboard_data()

        # Add orchestrator status if available
        if dashboard_state['orchestrator']:
            data['orchestrator_status'] = dashboard_state['orchestrator'].get_status()

        return data
    except Exception as e:
        logger.error(f"Error getting dashboard data: {e}")
        return {}


def broadcast_updates():
    """Background thread to broadcast updates to all connected clients"""
    logger.info("Started update broadcaster")

    while True:
        try:
            if dashboard_state['clients_connected'] > 0:
                # Get fresh data
                data = get_dashboard_data()

                # Broadcast to all connected clients
                socketio.emit('update', data)

            # Sleep for update interval
            time.sleep(config.DASHBOARD_CONFIG['update_interval'] / 1000)

        except Exception as e:
            logger.error(f"Error broadcasting update: {e}")
            time.sleep(1)


def start_update_broadcaster():
    """Start the background update broadcaster"""
    if dashboard_state['update_thread'] is None or not dashboard_state['update_thread'].is_alive():
        dashboard_state['update_thread'] = threading.Thread(
            target=broadcast_updates,
            daemon=True
        )
        dashboard_state['update_thread'].start()
        logger.info("Update broadcaster started")


# ════════════════════════════════════════════════════════════════════════════════
# CONTROL ENDPOINTS (Start/Stop uploads)
# ════════════════════════════════════════════════════════════════════════════════

@app.route('/api/control/start', methods=['POST'])
def start_uploads():
    """Start upload processing"""
    try:
        if dashboard_state['orchestrator']:
            # Start orchestrator if not running
            if not dashboard_state['orchestrator'].running:
                dashboard_state['orchestrator'].start()

            return jsonify({
                'success': True,
                'message': 'Uploads started'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Orchestrator not initialized'
            }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/control/stop', methods=['POST'])
def stop_uploads():
    """Stop upload processing"""
    try:
        if dashboard_state['orchestrator']:
            dashboard_state['orchestrator'].stop()

            return jsonify({
                'success': True,
                'message': 'Uploads stopped'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Orchestrator not initialized'
            }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/control/pause_device/<device_id>', methods=['POST'])
def pause_device(device_id):
    """Pause a specific device"""
    try:
        if dashboard_state['orchestrator']:
            if device_id in dashboard_state['orchestrator'].workers:
                worker = dashboard_state['orchestrator'].workers[device_id]
                worker.status = 'paused'

                return jsonify({
                    'success': True,
                    'message': f'Device {device_id} paused'
                })
            else:
                return jsonify({
                    'success': False,
                    'error': f'Device {device_id} not found'
                }), 404
        else:
            return jsonify({
                'success': False,
                'error': 'Orchestrator not initialized'
            }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# ════════════════════════════════════════════════════════════════════════════════
# EXPORT ENDPOINTS
# ════════════════════════════════════════════════════════════════════════════════

@app.route('/api/export/csv')
def export_csv():
    """Export statistics to CSV"""
    try:
        import csv
        from io import StringIO

        output = StringIO()
        writer = csv.writer(output)

        # Header
        writer.writerow(['Date', 'Total', 'Successful', 'Failed', 'Success Rate'])

        # Data
        stats = db.get_statistics(days=30)
        for stat in stats:
            writer.writerow([
                stat['date'],
                stat['total_uploads'],
                stat['successful_uploads'],
                stat['failed_uploads'],
                f"{stat['success_rate']:.2f}%"
            ])

        # Return as downloadable file
        from flask import Response
        return Response(
            output.getvalue(),
            mimetype='text/csv',
            headers={'Content-Disposition': 'attachment; filename=statistics.csv'}
        )
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# ════════════════════════════════════════════════════════════════════════════════
# STATIC FILES
# ════════════════════════════════════════════════════════════════════════════════

@app.route('/static/<path:path>')
def send_static(path):
    """Serve static files"""
    return send_from_directory('static', path)


# ════════════════════════════════════════════════════════════════════════════════
# MAIN RUNNER
# ════════════════════════════════════════════════════════════════════════════════

def run_dashboard(orchestrator=None):
    """
    Run the dashboard server

    Args:
        orchestrator: Optional AutomationOrchestrator instance
    """
    dashboard_state['orchestrator'] = orchestrator

    # Start update broadcaster
    start_update_broadcaster()

    # Print startup info
    logger.info("=" * 80)
    logger.info("🚀 TikTok Automation Dashboard Starting...")
    logger.info("=" * 80)
    logger.info(f"Dashboard URL: http://localhost:{config.DASHBOARD_CONFIG['port']}")
    logger.info(f"WebSocket: {'Enabled' if config.DASHBOARD_CONFIG['websocket_enabled'] else 'Disabled'}")
    logger.info(f"Update Interval: {config.DASHBOARD_CONFIG['update_interval']}ms")
    logger.info("=" * 80)

    # Run server
    socketio.run(
        app,
        host=config.DASHBOARD_CONFIG['host'],
        port=config.DASHBOARD_CONFIG['port'],
        debug=config.DASHBOARD_CONFIG['debug'],
        allow_unsafe_werkzeug=True  # For development only
    )


if __name__ == "__main__":
    # Run standalone (without orchestrator)
    run_dashboard()
