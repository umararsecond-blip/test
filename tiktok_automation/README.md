# TikTok Automation System

A complete Python automation system for uploading videos to TikTok using ADB (Android Debug Bridge) to control Android devices connected via USB.

## Features

- **Multi-Device Support**: Manage up to 3 Android devices simultaneously
- **Multi-Account Management**: Handle 24 TikTok accounts (8 per device)
- **Automated Upload Flow**: Complete automation from video transfer to posting
- **Flexible Posting**: Save as drafts or post immediately
- **Manual/Auto Account Switching**: Choose your preferred account switching method
- **Smart Queueing**: CSV-based upload queue with validation
- **Comprehensive Logging**: Colored console output and detailed file logs
- **Statistics Tracking**: Upload success rates, timing, and device performance
- **Duplicate Prevention**: Automatic tracking to prevent re-uploads
- **Error Handling**: Robust retry logic and error recovery

## System Requirements

### Hardware
- Computer (Windows, macOS, or Linux)
- 1-3 Android devices with:
  - USB debugging enabled
  - TikTok app installed
  - USB cable connection

### Software
- Python 3.7 or higher
- ADB (Android Debug Bridge)
- TikTok app on each device

## Quick Start

### 1. Installation

```bash
# Clone or download this repository
cd tiktok_automation

# Install Python dependencies
pip install -r requirements.txt
```

### 2. Install ADB

**Windows:**
1. Download [Android SDK Platform Tools](https://developer.android.com/studio/releases/platform-tools)
2. Extract to `C:\platform-tools\`
3. Add to PATH: `C:\platform-tools\`

**macOS:**
```bash
brew install android-platform-tools
```

**Linux:**
```bash
sudo apt install android-tools-adb  # Debian/Ubuntu
# or
sudo pacman -S android-tools        # Arch Linux
```

### 3. Setup Android Devices

1. Enable **Developer Options**:
   - Go to Settings → About Phone
   - Tap "Build Number" 7 times

2. Enable **USB Debugging**:
   - Settings → Developer Options
   - Enable "USB debugging"

3. Connect device via USB and accept the debugging prompt

4. Verify connection:
```bash
adb devices
```

### 4. Configure Devices

1. Get device IDs:
```bash
adb devices
```

2. Update `config.py` with your actual device IDs:
```python
DEVICES = {
    "device1": {
        "name": "Samsung Galaxy A15",
        "adb_id": "YOUR_DEVICE_ID_HERE",  # Replace with actual ID
        # ...
    }
}
```

### 5. Find Screen Coordinates

**CRITICAL STEP**: Each device has different screen positions for TikTok buttons.

```bash
python coordinate_finder.py
```

Follow the guided walkthrough to find coordinates for all buttons:
- Plus button (+)
- Upload button
- Video selection
- Caption field
- Post/Draft buttons
- Account switching controls

Update the coordinates in `config.py`.

### 6. Create Upload Queue

Edit `data/upload_queue.csv`:

```csv
video_file,caption,hashtags,account
video1.mp4,Amazing business tips,#business #entrepreneur,account1
video2.mp4,Financial freedom guide,#finance #money,account1
```

Place video files in the `videos/` folder.

### 7. Test Your Setup

```bash
python test_setup.py
```

This checks:
- ADB installation
- Device connections
- TikTok app accessibility
- Directory structure
- Configuration validity

### 8. Run Automation

```bash
# Process default queue
python main.py

# Use custom CSV
python main.py --csv my_queue.csv

# Test mode
python main.py --test
```

**Windows users** can also double-click `run.bat`.

## Configuration Guide

### config.py Settings

#### Posting Mode
```python
POSTING_MODE = 'draft'  # or 'post'
```
- `'draft'`: Saves videos as drafts (safer, allows manual review)
- `'post'`: Posts videos immediately

#### Account Switching
```python
ACCOUNT_SWITCHING_MODE = 'manual'  # or 'auto'
```
- `'manual'`: Script pauses, you switch accounts manually (recommended)
- `'auto'`: Script attempts automatic switching (experimental)

#### Upload Limits
```python
MAX_UPLOADS_PER_ACCOUNT_PER_DAY = 5
MAX_TOTAL_UPLOADS_PER_SESSION = 50
```

#### Timing Settings
```python
TAP_DELAY_MIN = 2.0  # Minimum delay between taps
TAP_DELAY_MAX = 4.0  # Maximum delay between taps
```
Randomized delays make automation appear more human-like.

## Daily Workflow

### Standard Workflow

1. **Prepare videos**: Place videos in `videos/` folder
2. **Update queue**: Edit `data/upload_queue.csv`
3. **Connect devices**: Plug in Android devices via USB
4. **Run automation**:
   ```bash
   python main.py
   ```
5. **Monitor progress**: Watch console output for status
6. **Review drafts**: (If using draft mode) Open TikTok and post manually

### Manual Account Switching

When using manual mode:
1. Script uploads to current account
2. When switching needed, script shows:
   ```
   MANUAL ACCOUNT SWITCH REQUIRED
   Please switch to account: account2
   Press ENTER when ready...
   ```
3. You manually switch accounts on the device
4. Press ENTER to continue

## File Structure

```
tiktok_automation/
├── config.py              # All configuration settings
├── main.py                # Main entry point
├── tiktok_uploader.py     # Upload logic
├── device_controller.py   # ADB wrapper
├── logger.py              # Logging system
├── coordinate_finder.py   # Interactive coordinate tool
├── test_setup.py          # System checker
├── requirements.txt       # Python dependencies
├── run.bat                # Windows launcher
├── videos/                # Place videos here
├── logs/                  # Automatic logs
└── data/
    ├── upload_queue.csv   # Upload queue
    └── upload_history.json # Duplicate tracking
```

## Tools Reference

### coordinate_finder.py

Interactive tool to find button coordinates:

```bash
python coordinate_finder.py
```

**Features:**
- Monitor tap coordinates in real-time
- Test specific coordinates
- Guided walkthrough for all buttons
- Export to config.py format
- Take screenshots

### test_setup.py

Comprehensive system checker:

```bash
python test_setup.py
```

**Checks:**
- ADB installation and version
- Python dependencies
- Device connections
- TikTok app installation
- Directory structure
- Configuration validity

## Troubleshooting

### Device Not Detected

**Problem**: `adb devices` shows empty or "unauthorized"

**Solutions:**
1. Accept USB debugging prompt on device
2. Try different USB cable (use data cable, not charge-only)
3. Disable and re-enable USB debugging
4. Revoke USB debugging authorizations and reconnect
5. Try different USB port

### Wrong Tap Coordinates

**Problem**: Automation taps wrong locations

**Solutions:**
1. Run `coordinate_finder.py` again
2. Use "Monitor tap coordinates" to verify positions
3. Test each coordinate individually
4. Update coordinates in `config.py`
5. Different TikTok versions may have different layouts

### TikTok App Not Responding

**Problem**: App doesn't open or respond to taps

**Solutions:**
1. Manually open TikTok and verify it works
2. Check if screen is locked/sleeping
3. Increase delays in config.py:
   ```python
   APP_LAUNCH_DELAY = 8.0  # Give app more time to load
   SCREEN_CHANGE_DELAY = 5.0
   ```
4. Clear TikTok app cache (Settings → Apps → TikTok → Clear Cache)

### Upload Failures

**Problem**: Uploads consistently fail

**Solutions:**
1. Check logs in `logs/` folder for error details
2. Enable screenshots on error:
   ```python
   SCREENSHOT_ON_ERROR = True
   ```
3. Reduce upload speed:
   ```python
   TAP_DELAY_MIN = 3.0
   TAP_DELAY_MAX = 6.0
   ```
4. Test manually to ensure TikTok upload flow works
5. Check for TikTok app updates

### Account Switching Issues

**Problem**: Cannot switch accounts automatically

**Solutions:**
1. Use manual mode:
   ```python
   ACCOUNT_SWITCHING_MODE = 'manual'
   ```
2. Update account slot coordinates in `config.py`
3. TikTok interface may vary between devices

### CSV Loading Errors

**Problem**: "CSV file not found" or "Invalid CSV"

**Solutions:**
1. Verify file exists: `data/upload_queue.csv`
2. Check CSV format (must have: video_file, caption, hashtags, account)
3. Ensure no special characters in filenames
4. Use UTF-8 encoding

### Permission Errors

**Problem**: "Permission denied" errors

**Solutions:**
1. Run terminal/command prompt as administrator (Windows)
2. Check file permissions on Linux/macOS:
   ```bash
   chmod +x *.py
   ```
3. Verify ADB has proper permissions

## Advanced Usage

### Custom CSV File

```bash
python main.py --csv my_custom_queue.csv
```

### Scheduling Uploads

Use cron (Linux/macOS) or Task Scheduler (Windows) to run automatically:

```bash
# Run every day at 10 AM
0 10 * * * cd /path/to/tiktok_automation && python main.py
```

### Distributing Uploads

The system automatically distributes uploads based on account assignments:
- `account1-8` → Device 1
- `account9-16` → Device 2
- `account17-24` → Device 3

### Multiple Upload Sessions

Process different queues sequentially:

```bash
python main.py --csv morning_posts.csv
python main.py --csv afternoon_posts.csv
python main.py --csv evening_posts.csv
```

## Safety Features

### Built-in Protections
- **Daily limits**: Prevents excessive uploads per account
- **Duplicate prevention**: Tracks uploaded videos
- **Random delays**: Mimics human behavior
- **Error recovery**: Automatic retries on failures
- **Safe defaults**: Draft mode as default

### Best Practices
1. Start with draft mode to review before posting
2. Test with 1-2 uploads first
3. Monitor first full run closely
4. Don't exceed TikTok's posting limits
5. Use natural-looking delays (2-5 seconds)
6. Keep devices charged during automation
7. Ensure stable USB connections

## Limitations

- Requires USB connection (wireless ADB not recommended)
- Coordinates must be configured per device
- TikTok app updates may change interface
- Cannot handle CAPTCHA or 2FA prompts
- Manual review needed for draft approval
- Account limits apply (per TikTok's terms)

## Legal and Ethical Considerations

- **TikTok Terms of Service**: Ensure compliance with TikTok's ToS
- **Automation**: Use responsibly and within platform limits
- **Content**: You're responsible for uploaded content
- **Accounts**: Only use accounts you own or have permission to manage
- **Rate Limits**: Respect TikTok's posting limits

## Support

### Getting Help

1. Check this README thoroughly
2. Review logs in `logs/` folder
3. Run `python test_setup.py` to diagnose issues
4. Check coordinates with `coordinate_finder.py`

### Common Resources

- [ADB Documentation](https://developer.android.com/studio/command-line/adb)
- [TikTok Creator Portal](https://www.tiktok.com/creators/)
- [Python Documentation](https://docs.python.org/)

## Contributing

Feel free to enhance this system:
- Add new features
- Improve error handling
- Support more devices
- Optimize coordinates detection

## License

This project is for educational and personal use. Ensure compliance with TikTok's terms of service and local regulations.

## Changelog

### Version 1.0.0
- Initial release
- Multi-device support (3 devices)
- Multi-account management (24 accounts)
- Automated upload workflow
- Manual and automatic account switching
- Comprehensive logging and statistics
- Coordinate finder tool
- Setup checker tool

## Acknowledgments

Built with:
- Python 3
- ADB (Android Debug Bridge)
- pandas for CSV handling

---

**Happy Automating! 🚀**

For questions or issues, review the troubleshooting section or check the generated logs.
