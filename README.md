# 🔐 Professional Password Manager

A secure, professional-grade command-line password manager with military-grade AES-256 encryption. Built for security, privacy, and ease of use.

## ✨ Features

### Security Features
- **AES-256 Encryption** - Industry-standard encryption for all stored passwords
- **PBKDF2 Key Derivation** - 100,000 iterations for strong key generation
- **Master Password Protection** - Single password to access all stored credentials
- **Local Storage** - Your passwords never leave your computer (SQLite database)
- **Salted Hashing** - Unique salt for each encryption operation

### Functionality
- ✅ **Add/Store Passwords** - Securely store passwords with metadata (service, username, category, notes, URL)
- 🔍 **Search & Retrieve** - Fast search by service name, username, category, or notes
- 📋 **List All Passwords** - View all stored credentials
- ✏️ **Update Passwords** - Modify existing password entries
- 🗑️ **Delete Passwords** - Remove unwanted entries
- 🎲 **Password Generator** - Create strong, random passwords with customizable length and complexity
- 💪 **Password Strength Checker** - Analyze password strength and get improvement suggestions
- 📋 **Clipboard Integration** - Automatically copy passwords to clipboard
- 💾 **Export to JSON** - Backup your password database

## 🚀 Installation & Setup

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- `cryptography` - For AES-256 encryption
- `pyperclip` - For clipboard functionality

### Step 2: Run the Password Manager

```bash
python password_manager.py
```

### Step 3: First-Time Setup

On first run, you'll be prompted to create a **master password**:

```
⚠️  First time setup - Please create a master password
This password will encrypt all your stored passwords.
⚠️  IMPORTANT: If you forget this password, your data cannot be recovered!

Enter master password: ********
Confirm master password: ********
```

**⚠️ CRITICAL: Remember your master password! There is no recovery method if you forget it.**

## 📖 Usage Guide

### Main Menu

After unlocking with your master password, you'll see:

```
==============================================================
MENU:
  1. Add new password
  2. Get password
  3. List all passwords
  4. Search passwords
  5. Update password
  6. Delete password
  7. Generate secure password
  8. Check password strength
  9. Export to JSON
  0. Exit
==============================================================
```

### 1️⃣ Add New Password

Stores a new password entry:

```
Service name: Gmail
Username/Email: user@example.com
Generate password? (y/n): y
Password length (default 16): 20
Generated password: aB3$xK9#mP2&wQ5@yR7!
📋 Password copied to clipboard!
Category (optional): Email
URL (optional): https://mail.google.com
Notes (optional): Personal email account
```

### 2️⃣ Get Password

Retrieve a stored password:

```
Service name: Gmail

✅ Found 1 result(s):

--- Result 1 ---
Service: Gmail
Username: user@example.com
Password: aB3$xK9#mP2&wQ5@yR7!
Category: Email
URL: https://mail.google.com
Notes: Personal email account
📋 Password copied to clipboard!
```

### 3️⃣ List All Passwords

View all stored passwords (with option to show/hide passwords):

```
Show passwords? (y/n): n

📋 Stored Passwords (5 total):
================================================================================
ID: 1 | Gmail [Email]
  Username: user@example.com
  Password: ••••••••
  Created: 2025-11-15 10:30:45
--------------------------------------------------------------------------------
ID: 2 | GitHub [Development]
  Username: developer123
  Password: ••••••••
  Created: 2025-11-15 10:35:12
--------------------------------------------------------------------------------
```

### 4️⃣ Search Passwords

Search across all fields:

```
Search query: email

🔍 Search Results for 'email' (2 found):
================================================================================
ID: 1 | Gmail [Email]
  Username: user@example.com
  Password: ••••••••
  URL: https://mail.google.com
--------------------------------------------------------------------------------
ID: 3 | Outlook [Email]
  Username: user@outlook.com
  Password: ••••••••
  URL: https://outlook.com
--------------------------------------------------------------------------------
```

### 5️⃣ Update Password

Change an existing password:

```
Entry ID: 1
New password: ********
✅ Password updated successfully!
```

### 6️⃣ Delete Password

Remove a password entry:

```
Entry ID: 2
Are you sure you want to delete entry 2? (yes/no): yes
✅ Password for 'GitHub' deleted successfully!
```

### 7️⃣ Generate Secure Password

Create a strong random password:

```
Length (default 16): 24

✅ Generated password: Xk9$mP2&wQ5@yR7!aB3$xK9#
Strength: STRONG 💪 (7/7)
📋 Password copied to clipboard!
```

### 8️⃣ Check Password Strength

Analyze any password:

```
Enter password to check: ********

Strength: WEAK ❌
Score: 2/7

Suggestions to improve:
  • Password should be at least 12 characters
  • Add uppercase letters
  • Add special characters
```

### 9️⃣ Export to JSON

Backup your passwords:

```
Export filepath (default: passwords_export.json): backup.json
Include passwords in plain text? (y/n): n
✅ Exported 5 passwords to backup.json
```

## 🔒 Security Best Practices

1. **Master Password**
   - Use a strong, unique master password (12+ characters)
   - Include uppercase, lowercase, numbers, and symbols
   - Never share your master password
   - Don't use it anywhere else

2. **Database File**
   - The `passwords.db` file contains your encrypted passwords
   - Keep regular backups in a secure location
   - Never share this file publicly
   - The `.gitignore` file prevents accidental commits

3. **Generated Passwords**
   - Use the built-in password generator for new accounts
   - Recommended length: 16-24 characters
   - Enable all character types (uppercase, lowercase, numbers, symbols)

4. **Regular Maintenance**
   - Update passwords regularly for critical accounts
   - Delete old/unused password entries
   - Export backups periodically

## 🏗️ Technical Details

### Encryption Specification
- **Algorithm**: AES-256 (Fernet symmetric encryption)
- **Key Derivation**: PBKDF2-HMAC-SHA256
- **Iterations**: 100,000 (resistant to brute-force attacks)
- **Salt**: Unique 32-byte random salt for each operation
- **Backend**: Python cryptography library (OpenSSL)

### Database Schema

**master table**:
- `id`: Primary key
- `password_hash`: PBKDF2 hash of master password
- `salt`: Salt for master password hashing
- `encryption_salt`: Salt for encryption key derivation

**passwords table**:
- `id`: Auto-increment primary key
- `service`: Service/website name
- `username`: Account username/email
- `password`: Encrypted password (AES-256)
- `category`: Optional category tag
- `notes`: Optional notes
- `url`: Optional website URL
- `created_at`: Timestamp of creation
- `modified_at`: Timestamp of last modification

### File Structure
```
.
├── password_manager.py    # Main application
├── requirements.txt       # Python dependencies
├── passwords.db          # SQLite database (created on first run)
├── .gitignore           # Prevents accidental commits
└── README.md           # This file
```

## 🛠️ Troubleshooting

### Issue: "No module named 'cryptography'"
**Solution**: Install dependencies
```bash
pip install -r requirements.txt
```

### Issue: "Clipboard copy failed"
**Solution**: pyperclip requires additional setup on some systems

**Linux**:
```bash
sudo apt-get install xclip  # or xsel
```

**macOS**: Works out of the box

**Windows**: Works out of the box

### Issue: "Forgot master password"
**Solution**: Unfortunately, there is no way to recover your passwords if you forget the master password. This is by design for security. You'll need to:
1. Delete `passwords.db`
2. Start fresh with a new master password

## 📊 Password Strength Guidelines

| Strength | Score | Requirements |
|----------|-------|--------------|
| **STRONG 💪** | 6-7 | 12+ chars, uppercase, lowercase, numbers, symbols |
| **MODERATE ⚠️** | 4-5 | 8+ chars, mix of 3+ character types |
| **WEAK ❌** | 0-3 | Short or limited character variety |

## 🔐 Why Use This Password Manager?

### ✅ Advantages
- **100% Offline** - No internet connection required, no cloud storage
- **Complete Privacy** - Your passwords never leave your computer
- **Open Source** - Full transparency, no hidden backdoors
- **Military-Grade Encryption** - Same encryption used by governments
- **No Subscription** - Free forever, no premium features
- **Cross-Platform** - Works on Windows, macOS, Linux

### ⚠️ Considerations
- **No Cloud Sync** - You must manually backup and transfer between devices
- **No Mobile App** - Command-line only (desktop/laptop required)
- **No Password Recovery** - Forgotten master password = lost access
- **Single User** - Designed for individual use, not team sharing

## 🚨 Important Warnings

1. **⚠️ BACKUP YOUR DATABASE**: Regularly export and backup `passwords.db` to prevent data loss
2. **⚠️ REMEMBER MASTER PASSWORD**: Write it down and store in a secure physical location
3. **⚠️ KEEP SOFTWARE UPDATED**: Update Python and dependencies for security patches
4. **⚠️ SECURE YOUR COMPUTER**: This tool protects against remote attacks, but not physical access to your unlocked computer

## 📝 License

This is a personal password manager tool. Use at your own risk. The author is not responsible for any data loss or security breaches.

## 🤝 Support

For issues or questions:
1. Check the Troubleshooting section above
2. Review the security best practices
3. Ensure all dependencies are properly installed

## 🎯 Roadmap / Future Enhancements

Potential features for future versions:
- [ ] Two-factor authentication (2FA) code storage
- [ ] Password expiration reminders
- [ ] Breach detection (check against known breached passwords)
- [ ] Secure sharing (encrypted export for specific entries)
- [ ] Browser extension integration
- [ ] Automatic backup scheduling
- [ ] Password history tracking
- [ ] Custom password policies per service

---

**Stay secure! 🔐**
