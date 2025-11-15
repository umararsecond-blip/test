# 🚀 TikTok Automation System

A complete, scalable TikTok automation system with a **stunning Apple-inspired web dashboard**. Automate video uploads to TikTok using ADB (Android Debug Bridge) to control Android devices via USB.

![Dashboard Preview](docs/dashboard-preview.png)

## ✨ Features

### 🎯 Core Functionality
- ✅ **Multi-Device Support**: Control 10+ Android devices simultaneously
- ✅ **Multi-Account Management**: Manage 100+ TikTok accounts
- ✅ **Scalable Architecture**: Handle 400+ video uploads per day
- ✅ **Automated Uploads**: Upload videos with captions via ADB automation
- ✅ **Account Switching**: Seamlessly switch between TikTok accounts
- ✅ **Queue Management**: CSV-based upload queues for each account
- ✅ **Error Handling**: Robust retry logic and error recovery
- ✅ **Statistics Tracking**: Comprehensive logging and analytics

### 🎨 Premium Apple-Inspired Dashboard
- ✅ **Glassmorphism Design**: Frosted glass effects and subtle shadows
- ✅ **Real-time Updates**: WebSocket-powered live data
- ✅ **Smooth Animations**: Elegant fade-ins, hover effects, and transitions
- ✅ **Beautiful Charts**: Interactive analytics with Chart.js
- ✅ **Responsive Design**: Works on desktop, tablet, and mobile
- ✅ **Dark Theme**: Elegant dark mode with Apple's color palette
- ✅ **Live Monitoring**: Track uploads, devices, and accounts in real-time

## 📋 Requirements

### System Requirements
- **Python**: 3.8 or higher
- **ADB**: Android Debug Bridge (Platform Tools)
- **Android Devices**: USB debugging enabled
- **Operating System**: Windows, macOS, or Linux

### Android Device Setup
1. Enable **Developer Options** on your Android device
2. Enable **USB Debugging**
3. Connect device via USB
4. Authorize computer for USB debugging

## 🔧 Installation

### 1. Install ADB (Android Debug Bridge)

#### macOS
```bash
brew install android-platform-tools
```

#### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install android-tools-adb
```

#### Windows
Download [Android SDK Platform Tools](https://developer.android.com/studio/releases/platform-tools) and add to PATH.

### 2. Verify ADB Installation
```bash
adb version
```

### 3. Clone Repository
```bash
git clone <your-repo-url>
cd tiktok_automation
```

### 4. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 5. Configure Devices & Accounts
Edit `config.py` and update:
- Device serial numbers (get with `adb devices`)
- Account assignments per device
- Screen coordinates for your device model
- Upload settings and timing

## 🎬 Quick Start

### 1. Connect Your Devices
```bash
adb devices
```
You should see your devices listed. Copy the serial numbers to `config.py`.

### 2. Calibrate Screen Coordinates
Run the coordinate helper to find tap positions for your device:
```bash
python device_controller.py
```
Take a screenshot and measure coordinates for:
- TikTok app icon
- "+" button
- Upload button
- Caption field
- Post button
- etc.

Update the `COORDINATES` section in `config.py`.

### 3. Create Upload Queues
Create CSV files in `upload_queues/` folder:

**Format: `accountName.csv`**
```csv
video_path,caption
/path/to/video1.mp4,"Amazing content! 🔥 #fyp #viral"
/path/to/video2.mp4,"Check this out! ✨ #trending"
```

See `upload_queues/EXAMPLE_TEMPLATE.csv` for reference.

### 4. Start the System
```bash
python main.py
```

The dashboard will be available at: **http://localhost:5000**

## 📊 Dashboard Features

### Hero Statistics
- **Uploads Today**: Real-time upload count with progress bar
- **Success Rate**: Percentage of successful uploads
- **Active Devices**: Number of devices currently uploading
- **Active Accounts**: Accounts with uploads today

### Device Monitoring
- Live status for each device
- Current account and upload progress
- Success/failure statistics per device
- Device performance metrics

### Live Uploads
- Real-time view of active uploads
- Progress indicators for each upload
- Upload duration and status

### Accounts Table
- Comprehensive account statistics
- Search and filter functionality
- Upload history per account
- Last upload timestamp

### Analytics Charts
- **Upload Trends**: Daily upload volume over time
- **Device Performance**: Uploads per device
- **Success Rate**: Success vs. failure distribution
- **Peak Hours**: Upload activity by hour

## 🗂️ Project Structure

```
tiktok_automation/
├── config.py                 # Master configuration
├── main.py                   # System orchestrator
├── dashboard.py              # Flask web server
├── database.py               # SQLite database management
├── logger.py                 # Logging system
├── device_controller.py      # ADB wrapper
├── tiktok_uploader.py        # Upload engine
├── requirements.txt          # Python dependencies
├── templates/
│   └── index.html           # Dashboard HTML
├── static/
│   ├── css/
│   │   └── dashboard.css    # Apple-inspired styles
│   └── js/
│       └── dashboard.js     # Dashboard interactivity
├── upload_queues/           # CSV upload queues
├── logs/                    # System logs
├── videos/                  # Video storage
└── README.md
```

## ⚙️ Configuration

### Device Configuration (`config.py`)
```python
DEVICES = {
    "device1": {
        "name": "Samsung A15 #1",
        "serial": "ABC123XYZ",  # From 'adb devices'
        "model": "Samsung A15",
        "accounts": ["account1", "account2", ...],
        "max_uploads_per_day": 40,
        "upload_interval_min": 300,  # 5 minutes
        "upload_interval_max": 900,  # 15 minutes
    },
    # ... more devices
}
```

### Screen Coordinates
These coordinates are device-specific. Use `adb shell getevent` or take screenshots to find exact positions:

```python
COORDINATES = {
    "tiktok_icon": (540, 1200),
    "plus_button": (540, 2200),
    "upload_button": (540, 2100),
    "description_field": (540, 800),
    "post_button": (900, 100),
    # ... more coordinates
}
```

### Upload Settings
```python
UPLOAD_SETTINGS = {
    "delay_between_taps": 1.5,
    "delay_after_upload": 3.0,
    "default_caption": "🔥 #fyp #viral #trending",
    "privacy": "public",
    "random_delay_variance": 0.3,
    "enable_screenshots": True,
}
```

## 🔍 Troubleshooting

### ADB Not Found
```bash
# Check if ADB is in PATH
which adb  # macOS/Linux
where adb  # Windows

# If not found, install ADB or add to PATH
```

### Device Not Detected
```bash
# Restart ADB server
adb kill-server
adb start-server
adb devices

# Check USB debugging is enabled on device
# Try a different USB cable or port
```

### Upload Failures
- Check screen coordinates are correct for your device
- Verify TikTok app is installed and logged in
- Ensure video files exist at specified paths
- Check device screen is unlocked during uploads
- Review logs in `logs/` folder for detailed errors

### Dashboard Not Loading
```bash
# Check if Flask is running
# Visit http://localhost:5000

# If port 5000 is busy, change in config.py:
DASHBOARD_CONFIG = {
    "port": 5001,  # Use different port
    # ...
}
```

## 🎯 Best Practices

### 1. Account Safety
- Don't exceed 4-5 uploads per account per day
- Use random delays between uploads (5-15 minutes)
- Vary captions and hashtags
- Monitor account health regularly

### 2. Device Management
- Keep devices charged and screen on
- Use quality USB cables
- Restart devices periodically
- Monitor device temperatures

### 3. Content Quality
- Use high-quality videos (1080x1920 recommended)
- Optimize file sizes (under 100MB)
- Use engaging captions with relevant hashtags
- Follow TikTok community guidelines

## 📈 Scaling Tips

### To 100+ Accounts:
1. Add more devices (1 device = 10 accounts recommended)
2. Distribute accounts evenly across devices
3. Adjust `max_uploads_per_day` per device
4. Monitor success rates and adjust timing

### To 400+ Uploads/Day:
1. Use 10+ devices
2. Optimize upload intervals
3. Prepare video queues in advance
4. Monitor system resources (CPU, memory)

## 🛡️ Safety & Compliance

⚠️ **Important**: This system is for educational and authorized use only.

- ✅ Use only on accounts you own or have permission to manage
- ✅ Follow TikTok's Terms of Service
- ✅ Respect rate limits and usage guidelines
- ✅ Monitor for any platform policy changes
- ❌ Don't use for spam or malicious content
- ❌ Don't exceed reasonable automation limits

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## 📄 License

This project is provided as-is for educational purposes. Use responsibly and at your own risk.

## 🙏 Acknowledgments

- **Flask** - Web framework
- **Chart.js** - Beautiful charts
- **Socket.IO** - Real-time communication
- **Android Debug Bridge** - Device automation
- **Apple Design** - UI/UX inspiration

## 📞 Support

For issues, questions, or feature requests:
- Open an issue on GitHub
- Check existing issues for solutions
- Review logs in `logs/` folder

---

**Built with ❤️ and inspired by Apple's design language**

🎨 Features premium glassmorphism, smooth animations, and elegant dark theme
🚀 Scalable to 100+ accounts and 10+ devices
📊 Real-time monitoring with beautiful analytics
✨ Production-ready with comprehensive error handling
