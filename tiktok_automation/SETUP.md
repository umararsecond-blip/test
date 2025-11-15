# 🛠️ TikTok Automation System - Detailed Setup Guide

## 📋 Table of Contents

1. [System Requirements](#system-requirements)
2. [ADB Installation](#adb-installation)
3. [Phone Setup](#phone-setup)
4. [Python Environment](#python-environment)
5. [Configuration](#configuration)
6. [Testing](#testing)
7. [Running the System](#running-the-system)
8. [Troubleshooting](#troubleshooting)

---

## System Requirements

### Hardware
- **Computer**: Any modern PC/Mac/Linux with 4GB+ RAM
- **Android Phones**: 1-10 devices (Samsung A15 recommended)
- **USB Cables**: Quality cables for each device
- **USB Hub**: If using multiple devices (powered hub recommended)

### Software
- **OS**: Linux, macOS, or Windows 10+
- **Python**: 3.8 or higher
- **ADB**: Android Debug Bridge
- **TikTok App**: Installed on all phones

---

## ADB Installation

### Linux (Ubuntu/Debian)

```bash
# Install ADB
sudo apt-get update
sudo apt-get install android-tools-adb

# Verify installation
adb version
```

### macOS

```bash
# Using Homebrew
brew install android-platform-tools

# Verify installation
adb version
```

### Windows

1. Download Android Platform Tools:
   - Visit: https://developer.android.com/studio/releases/platform-tools
   - Download ZIP file
   - Extract to `C:\adb`

2. Add to PATH:
   - Open System Properties > Environment Variables
   - Edit Path variable
   - Add: `C:\adb`

3. Verify installation:
   ```cmd
   adb version
   ```

---

## Phone Setup

### Enable Developer Options

1. Open **Settings**
2. Go to **About Phone**
3. Tap **Build Number** 7 times
4. Developer Options now enabled!

### Enable USB Debugging

1. Go to **Settings** > **Developer Options**
2. Enable **USB Debugging**
3. Enable **Stay Awake** (keeps screen on while charging)
4. Disable **Auto-Update** for TikTok

### Install and Login to TikTok

1. Install TikTok from Play Store
2. Login to your account
3. Complete any required verification
4. Grant all permissions (camera, storage, etc.)
5. Navigate to home screen

### Connect to Computer

1. Connect phone via USB cable
2. Phone will prompt "Allow USB Debugging"
3. Check "Always allow from this computer"
4. Tap **OK**

### Verify Connection

```bash
# List connected devices
adb devices

# You should see:
# List of devices attached
# R58N60XXXXXX    device
```

If you see "unauthorized", check your phone for the USB debugging prompt.

---

## Python Environment

### 1. Clone/Download Project

```bash
cd /path/to/your/projects
# If you have the code, just cd into the directory
cd tiktok_automation
```

### 2. Create Virtual Environment

```bash
# Linux/Mac
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Verify Installation

```bash
python -c "import flask; print('Flask installed!')"
python -c "import flask_socketio; print('SocketIO installed!')"
```

---

## Configuration

### 1. Get Device Serials

```bash
adb devices
```

Example output:
```
List of devices attached
R58N60ABCDEF    device
R58N60GHIJKL    device
```

### 2. Edit config.py

Open `config.py` and update device configurations:

```python
DEVICES = {
    "device1": {
        "name": "Samsung A15 #1",
        "serial": "R58N60ABCDEF",  # ← Update this!
        "model": "Samsung A15",
        "max_accounts": 10,
        "daily_uploads_per_account": 4,
        "icon": "📱",
        "status": "active"
    },
    "device2": {
        "name": "Samsung A15 #2",
        "serial": "R58N60GHIJKL",  # ← Update this!
        "model": "Samsung A15",
        "max_accounts": 10,
        "daily_uploads_per_account": 4,
        "icon": "📱",
        "status": "active"
    },
    # Add more devices as needed...
}
```

### 3. Calibrate Coordinates (If Needed)

If using different phone models, you may need to calibrate tap coordinates:

1. **Get Screen Size**:
   ```bash
   adb -s YOUR_SERIAL shell wm size
   # Output: Physical size: 1080x2340
   ```

2. **Take Screenshots**:
   ```bash
   adb -s YOUR_SERIAL shell screencap -p > screenshot.png
   ```

3. **Find Coordinates**:
   - Open screenshot in image editor
   - Hover over buttons to get X,Y coordinates
   - Update `COORDINATES` in `config.py`

### 4. Prepare Videos

```bash
# Create videos directory (if not exists)
mkdir -p videos

# Copy your video files
cp /path/to/your/videos/*.mp4 videos/

# Verify
ls -lh videos/
```

### 5. Create Upload Queue

Copy the sample and edit:

```bash
cp data/upload_queue_sample.csv data/upload_queue.csv
```

Edit `data/upload_queue.csv`:

```csv
device_id,account_id,video_path,caption,hashtags
device1,account1,videos/my_video1.mp4,Amazing content! 🔥,#fyp #viral
device1,account2,videos/my_video2.mp4,Check this out!,#foryou #trending
```

---

## Testing

### 1. Test Device Connection

```bash
python3 device_controller.py
```

Expected output:
```
Scanning for connected devices...
Found 2 device(s):

Testing device: R58N60ABCDEF
  Model: SM-A155F
  Android: 13
  Screen: (1080, 2340)
  Battery: 87%
  TikTok Running: False
```

### 2. Test Database

```bash
python3 database.py
```

Expected output:
```
Database initialized successfully!
Database path: /path/to/data/tiktok_automation.db
```

### 3. Test Logger

```bash
python3 logger.py
```

You should see colored output with test messages.

### 4. Test Upload (Dry Run)

Before running real uploads, test with one device:

```bash
# Edit config.py to only enable device1
# Set daily_uploads_per_account to 1
# Create upload_queue.csv with only 1 entry

python3 main.py
```

Watch the phone screen - it should:
1. ✅ Wake up
2. ✅ Open TikTok
3. ✅ Navigate to upload screen
4. ✅ Select video
5. ✅ Add caption
6. ✅ Post video

---

## Running the System

### Option 1: Quick Start Scripts

**Linux/Mac:**
```bash
./run_dashboard.sh
```

**Windows:**
```cmd
run_dashboard.bat
```

### Option 2: Manual Start

**Terminal 1 - Start Dashboard:**
```bash
source venv/bin/activate  # Windows: venv\Scripts\activate
python dashboard.py
```

**Terminal 2 - Start Automation:**
```bash
source venv/bin/activate  # Windows: venv\Scripts\activate
python main.py
```

### Access Dashboard

Open browser: **http://localhost:5000**

You should see:
- ✅ Hero stats with real numbers
- ✅ Device cards showing status
- ✅ Live upload feed
- ✅ Accounts table
- ✅ Analytics charts

---

## Troubleshooting

### ❌ ADB device not found

**Solution:**
```bash
# Restart ADB
adb kill-server
adb start-server

# Check connection
adb devices

# If still not detected:
# 1. Try different USB cable
# 2. Try different USB port
# 3. Re-enable USB debugging on phone
# 4. Restart phone
```

### ❌ Permission denied errors

**Linux:**
```bash
# Add user to plugdev group
sudo usermod -aG plugdev $USER

# Create udev rules
sudo nano /etc/udev/rules.d/51-android.rules

# Add:
SUBSYSTEM=="usb", ATTR{idVendor}=="04e8", MODE="0666", GROUP="plugdev"

# Reload
sudo udevadm control --reload-rules
```

### ❌ Upload fails - wrong coordinates

**Solution:**
1. Take screenshot: `adb shell screencap -p > screen.png`
2. Open in image editor
3. Find exact X,Y coordinates of buttons
4. Update `COORDINATES` in `config.py`
5. Test one upload

### ❌ TikTok app crashes

**Solution:**
1. Clear app cache: Settings > Apps > TikTok > Clear Cache
2. Update TikTok to latest version
3. Restart phone
4. Re-login to account

### ❌ Dashboard shows 0 devices

**Solution:**
1. Check `config.py` device serials match `adb devices` output
2. Ensure devices are connected via USB
3. Restart dashboard: `Ctrl+C` then `python dashboard.py`

### ❌ ModuleNotFoundError

**Solution:**
```bash
# Ensure virtual environment is activated
source venv/bin/activate  # or venv\Scripts\activate

# Reinstall dependencies
pip install -r requirements.txt
```

### ❌ Port 5000 already in use

**Solution:**
```bash
# Find process using port 5000
lsof -i :5000  # Linux/Mac
netstat -ano | findstr :5000  # Windows

# Kill process or change port in config.py:
DASHBOARD_CONFIG = {
    "port": 8080,  # Change to different port
}
```

---

## Best Practices

### 📱 Phone Maintenance

1. **Keep Charged**: Use powered USB hub
2. **Screen On**: Enable "Stay Awake" in Developer Options
3. **Airplane Mode**: Enable with WiFi on (prevents calls)
4. **Do Not Disturb**: Prevents notification interruptions

### 🔐 Security

1. **Use Test Accounts**: Don't risk main accounts
2. **Respect Limits**: Stick to 4 uploads per account per day
3. **Vary Timing**: Add randomization (already built in)
4. **Monitor Bans**: Check accounts daily

### 📊 Monitoring

1. **Check Dashboard**: Monitor success rates
2. **Review Logs**: Check `logs/` directory daily
3. **Database Backups**: Backup `data/tiktok_automation.db`
4. **Error Screenshots**: Review `logs/*.png` for errors

### ⚡ Performance

1. **Quality Cables**: Poor cables = disconnections
2. **Stable Power**: Use surge protector
3. **Fast Internet**: Good WiFi or mobile data
4. **Clean Queue**: Remove old entries from CSV

---

## Next Steps

1. ✅ **Start Small**: Test with 1-2 devices first
2. ✅ **Monitor Closely**: Watch first 10 uploads
3. ✅ **Adjust Timings**: Tune delays if needed
4. ✅ **Scale Up**: Add more devices gradually
5. ✅ **Automate**: Set up cron jobs for automation

---

## Support

If you encounter issues:

1. Check this guide first
2. Review logs in `logs/` directory
3. Check error screenshots
4. Search for similar issues
5. Open GitHub issue with:
   - Error message
   - Log output
   - Screenshot
   - System info

---

**Happy Automating! 🚀**
