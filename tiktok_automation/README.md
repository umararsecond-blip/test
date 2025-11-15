# 🚀 TikTok Automation System

**A complete, scalable TikTok video automation system with a stunning Apple-inspired web dashboard**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0.0-green.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## ✨ Features

### 🎯 Core Automation
- ✅ **Multi-Device Support**: Control 10+ Android devices simultaneously via ADB
- ✅ **Account Management**: Handle 100+ TikTok accounts with automated switching
- ✅ **Batch Uploads**: Upload 400+ videos per day with intelligent queuing
- ✅ **Smart Retry**: Automatic retry mechanism with exponential backoff
- ✅ **Error Handling**: Screenshot capture on errors for debugging
- ✅ **Rate Limiting**: Respect daily upload limits per account

### 🍎 Premium Dashboard
- ✅ **Apple-Inspired Design**: Minimalist, elegant UI with glassmorphism effects
- ✅ **Real-Time Updates**: WebSocket-powered live monitoring
- ✅ **Beautiful Analytics**: Interactive Chart.js visualizations
- ✅ **Responsive Design**: Works perfectly on desktop, tablet, and mobile
- ✅ **Dark Theme**: Easy on the eyes with premium color palette
- ✅ **Smooth Animations**: Delightful micro-interactions throughout

### 📊 Advanced Features
- ✅ **SQLite Database**: Persistent storage for all statistics and logs
- ✅ **CSV Export**: Export statistics and reports
- ✅ **Multi-Threading**: Concurrent uploads across all devices
- ✅ **Progress Tracking**: Real-time upload progress monitoring
- ✅ **Success Rate Monitoring**: Track performance metrics
- ✅ **Device Health**: Monitor battery, connectivity, and status

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   Web Dashboard (Flask)                     │
│              Apple-Inspired Premium Interface               │
└───────────────────┬─────────────────────────────────────────┘
                    │ WebSocket
                    ▼
┌─────────────────────────────────────────────────────────────┐
│              Automation Orchestrator (Python)                │
│         Manages devices, accounts, and upload queue         │
└───────┬──────────────┬──────────────┬──────────────┬────────┘
        │              │              │              │
        ▼              ▼              ▼              ▼
   ┌────────┐    ┌────────┐    ┌────────┐    ┌────────┐
   │Device 1│    │Device 2│    │Device 3│    │Device N│
   │Worker  │    │Worker  │    │Worker  │    │Worker  │
   └────┬───┘    └────┬───┘    └────┬───┘    └────┬───┘
        │             │              │              │
        ▼             ▼              ▼              ▼
   ┌────────┐    ┌────────┐    ┌────────┐    ┌────────┐
   │  ADB   │    │  ADB   │    │  ADB   │    │  ADB   │
   └────┬───┘    └────┬───┘    └────┬───┘    └────┬───┘
        │             │              │              │
        ▼             ▼              ▼              ▼
   ┌────────┐    ┌────────┐    ┌────────┐    ┌────────┐
   │Android │    │Android │    │Android │    │Android │
   │Phone 1 │    │Phone 2 │    │Phone 3 │    │Phone N │
   └────────┘    └────────┘    └────────┘    └────────┘
```

---

## 📁 Project Structure

```
tiktok_automation/
├── main.py                    # Main orchestrator
├── config.py                  # Master configuration
├── dashboard.py               # Flask web server
├── tiktok_uploader.py         # Upload engine
├── device_controller.py       # ADB wrapper
├── logger.py                  # Logging system
├── database.py                # SQLite database manager
├── requirements.txt           # Python dependencies
├── README.md                  # This file
│
├── templates/
│   └── index.html            # Premium dashboard HTML
│
├── static/
│   ├── css/
│   │   └── dashboard.css     # Apple-inspired styling
│   └── js/
│       └── dashboard.js      # Interactive JavaScript
│
├── data/
│   ├── upload_queue.csv      # Upload queue (generated)
│   ├── upload_queue_sample.csv  # Sample queue
│   └── tiktok_automation.db  # SQLite database (auto-created)
│
├── logs/                     # System logs (auto-created)
└── videos/                   # Video files to upload
```

---

## 🚀 Quick Start

### Prerequisites

1. **Python 3.8+**
   ```bash
   python3 --version
   ```

2. **ADB (Android Debug Bridge)**
   ```bash
   # Linux
   sudo apt-get install android-tools-adb

   # macOS
   brew install android-platform-tools

   # Windows
   # Download from: https://developer.android.com/studio/releases/platform-tools
   ```

3. **Android Devices**
   - USB debugging enabled
   - TikTok app installed and logged in
   - Connected via USB

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd tiktok_automation
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure devices**
   - Edit `config.py`
   - Update device serial numbers (get from `adb devices`)
   - Adjust coordinates for your device screen resolution

5. **Prepare videos**
   - Place video files in the `videos/` directory
   - Supported formats: .mp4, .mov, .avi

### Usage

#### Option 1: Run with Dashboard (Recommended)

```bash
# Start the dashboard server
python dashboard.py
```

Then open your browser to: **http://localhost:5000**

#### Option 2: Run Standalone Automation

```bash
# Run the main automation script
python main.py
```

#### Option 3: Run Both Together

```bash
# Terminal 1: Start automation
python main.py

# Terminal 2: Start dashboard
python dashboard.py
```

---

## ⚙️ Configuration

### Device Setup

Edit `config.py` to configure your devices:

```python
DEVICES = {
    "device1": {
        "name": "Samsung A15 #1",
        "serial": "YOUR_DEVICE_SERIAL",  # Get from: adb devices
        "model": "Samsung A15",
        "max_accounts": 10,
        "daily_uploads_per_account": 4,
    },
    # Add more devices...
}
```

### Getting Device Serial

```bash
adb devices
# Output:
# List of devices attached
# R58N60XXXXXX    device  <- This is your serial number
```

### Coordinate Calibration

The coordinates in `config.py` are pre-configured for Samsung A15 (1080x2340). If using different devices:

1. Take screenshots of TikTok app
2. Use an image editor to find pixel coordinates
3. Update `COORDINATES` in `config.py`

### Upload Queue

Create `data/upload_queue.csv`:

```csv
device_id,account_id,video_path,caption,hashtags
device1,account1,videos/video1.mp4,Amazing! 🔥,#fyp #viral #trending
device1,account2,videos/video2.mp4,Check this!,#foryou #foryoupage
```

---

## 📊 Dashboard Features

### Hero Stats
- **Uploads Today**: Real-time count with progress bar
- **Success Rate**: Percentage with trend indicator
- **Active Devices**: Number of working devices
- **Active Accounts**: Accounts currently uploading

### Devices Section
- Grid view of all devices
- Status badges (Active, Idle, Error)
- Upload statistics per device
- Queue size and progress

### Live Uploads
- Real-time upload monitoring
- Animated progress indicators
- Device and account info
- Time remaining estimates

### Accounts Table
- Searchable and filterable
- Status tracking
- Daily limits monitoring
- Last upload timestamps
- Pagination support

### Analytics Charts
- **Upload Trends**: Line chart of daily uploads
- **Success Rate**: Performance over time
- **Device Performance**: Bar chart comparison
- Time period filters (Day, Week, Month)

---

## 🎨 Design Philosophy

The dashboard follows Apple's design language:

- **Minimalism**: Clean, uncluttered interface
- **Glassmorphism**: Frosted glass effects on cards
- **Smooth Animations**: 0.3s cubic-bezier transitions
- **Premium Typography**: SF Pro / Inter font family
- **Elegant Colors**: Dark theme with Apple's color palette
- **Generous Spacing**: Breathing room for content
- **Micro-Interactions**: Delightful hover effects

---

## 🔧 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Dashboard home page |
| `/api/status` | GET | Get system status |
| `/api/devices` | GET | Get all devices |
| `/api/accounts` | GET | Get accounts (paginated) |
| `/api/uploads` | GET | Get upload history |
| `/api/statistics` | GET | Get statistics for charts |
| `/api/today` | GET | Get today's stats |
| `/api/logs` | GET | Get system logs |
| `/api/control/start` | POST | Start all uploads |
| `/api/control/stop` | POST | Stop all uploads |
| `/api/export/csv` | GET | Export statistics to CSV |

---

## 🐛 Troubleshooting

### Device Not Detected

```bash
# 1. Check ADB connection
adb devices

# 2. Restart ADB server
adb kill-server
adb start-server

# 3. Re-enable USB debugging on phone
# Settings > Developer Options > USB Debugging
```

### Upload Fails

1. Check TikTok app is logged in
2. Verify coordinates match your device resolution
3. Check logs in `logs/` directory
4. Review error screenshots in `logs/`

### Dashboard Not Loading

```bash
# 1. Check Flask server is running
ps aux | grep dashboard.py

# 2. Check port 5000 is not in use
lsof -i :5000

# 3. Try different port in config.py
DASHBOARD_CONFIG = {
    "port": 8080,  # Change from 5000
}
```

---

## 📈 Performance Tips

1. **Use Quality USB Cables**: Poor cables cause connection drops
2. **Keep Phones Charged**: Low battery affects performance
3. **Stable Internet**: Fast Wi-Fi or mobile data
4. **Clean Upload Queue**: Remove completed uploads
5. **Monitor Logs**: Check for patterns in failures
6. **Rotate Accounts**: Don't overuse single accounts

---

## 🔐 Security Notes

⚠️ **Important Security Considerations:**

- Never commit `config.py` with real credentials
- Keep device serials private
- Use strong account passwords
- Don't share database files
- Regularly backup upload logs
- Monitor for suspicious activity

---

## 📝 License

MIT License - See LICENSE file for details

---

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

---

## 📞 Support

For issues, questions, or feature requests:

- Open an issue on GitHub
- Check existing issues first
- Provide logs and screenshots
- Include system information

---

## 🎉 Acknowledgments

- Flask framework for the web server
- Chart.js for beautiful charts
- Socket.IO for real-time communication
- Android Debug Bridge (ADB) team

---

## 🚧 Roadmap

- [ ] OCR verification of successful uploads
- [ ] Proxy support for IP rotation
- [ ] Video editing integration
- [ ] Scheduled uploads
- [ ] Advanced analytics (views, likes tracking)
- [ ] Email notifications
- [ ] Telegram bot integration
- [ ] Account health monitoring
- [ ] Auto-recovery from errors
- [ ] Cloud deployment guide

---

**Built with ❤️ for TikTok creators who want to scale**

*Remember to use responsibly and follow TikTok's Terms of Service*
