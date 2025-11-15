#!/usr/bin/env python3
"""
Professional Password Manager
Secure password storage with AES-256 encryption
"""

import os
import sys
import json
import sqlite3
import hashlib
import secrets
import string
import getpass
import pyperclip
from datetime import datetime
from base64 import b64encode, b64decode
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend
from cryptography.fernet import Fernet


class PasswordManager:
    """Professional password manager with strong encryption"""

    def __init__(self, db_path="passwords.db"):
        self.db_path = db_path
        self.cipher = None
        self.master_password_hash = None

    def _derive_key(self, password: str, salt: bytes) -> bytes:
        """Derive encryption key from master password using PBKDF2"""
        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        return b64encode(kdf.derive(password.encode()))

    def _hash_password(self, password: str, salt: bytes = None) -> tuple:
        """Hash password with salt for verification"""
        if salt is None:
            salt = os.urandom(32)
        pwdhash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000)
        return pwdhash, salt

    def initialize_database(self):
        """Create database schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Master password table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS master (
                id INTEGER PRIMARY KEY,
                password_hash BLOB NOT NULL,
                salt BLOB NOT NULL,
                encryption_salt BLOB NOT NULL
            )
        ''')

        # Passwords table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS passwords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                service TEXT NOT NULL,
                username TEXT NOT NULL,
                password BLOB NOT NULL,
                category TEXT,
                notes TEXT,
                url TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                modified_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Create indexes for faster searches
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_service ON passwords(service)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_category ON passwords(category)')

        conn.commit()
        conn.close()

    def set_master_password(self, password: str):
        """Set up master password on first run"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Check if master password already exists
        cursor.execute('SELECT COUNT(*) FROM master')
        if cursor.fetchone()[0] > 0:
            conn.close()
            print("❌ Master password already set!")
            return False

        # Generate salts
        password_salt = os.urandom(32)
        encryption_salt = os.urandom(32)

        # Hash master password
        pwd_hash, _ = self._hash_password(password, password_salt)

        # Store master password hash and salts
        cursor.execute('INSERT INTO master (password_hash, salt, encryption_salt) VALUES (?, ?, ?)',
                      (pwd_hash, password_salt, encryption_salt))

        conn.commit()
        conn.close()

        print("✅ Master password set successfully!")
        return True

    def unlock(self, password: str) -> bool:
        """Unlock password manager with master password"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('SELECT password_hash, salt, encryption_salt FROM master WHERE id = 1')
        result = cursor.fetchone()
        conn.close()

        if not result:
            print("❌ No master password set. Please set one first.")
            return False

        stored_hash, salt, encryption_salt = result

        # Verify password
        pwd_hash, _ = self._hash_password(password, salt)

        if pwd_hash != stored_hash:
            print("❌ Incorrect master password!")
            return False

        # Initialize cipher with derived key
        key = self._derive_key(password, encryption_salt)
        self.cipher = Fernet(key)

        print("✅ Password manager unlocked!")
        return True

    def add_password(self, service: str, username: str, password: str,
                    category: str = "", notes: str = "", url: str = ""):
        """Add a new password entry"""
        if not self.cipher:
            print("❌ Password manager is locked. Please unlock first.")
            return False

        # Encrypt password
        encrypted_password = self.cipher.encrypt(password.encode())

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO passwords (service, username, password, category, notes, url)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (service, username, encrypted_password, category, notes, url))

        conn.commit()
        conn.close()

        print(f"✅ Password for '{service}' added successfully!")
        return True

    def get_password(self, service: str) -> list:
        """Retrieve password(s) for a service"""
        if not self.cipher:
            print("❌ Password manager is locked. Please unlock first.")
            return []

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, service, username, password, category, notes, url, created_at, modified_at
            FROM passwords WHERE service LIKE ?
        ''', (f'%{service}%',))

        results = cursor.fetchall()
        conn.close()

        decrypted_results = []
        for row in results:
            try:
                decrypted_password = self.cipher.decrypt(row[3]).decode()
                decrypted_results.append({
                    'id': row[0],
                    'service': row[1],
                    'username': row[2],
                    'password': decrypted_password,
                    'category': row[4],
                    'notes': row[5],
                    'url': row[6],
                    'created_at': row[7],
                    'modified_at': row[8]
                })
            except Exception as e:
                print(f"⚠️  Error decrypting password for {row[1]}: {e}")

        return decrypted_results

    def list_all_passwords(self, show_passwords: bool = False):
        """List all stored passwords"""
        if not self.cipher:
            print("❌ Password manager is locked. Please unlock first.")
            return

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, service, username, password, category, created_at
            FROM passwords ORDER BY service
        ''')

        results = cursor.fetchall()
        conn.close()

        if not results:
            print("📋 No passwords stored yet.")
            return

        print(f"\n📋 Stored Passwords ({len(results)} total):")
        print("=" * 80)

        for row in results:
            password_display = "••••••••" if not show_passwords else self.cipher.decrypt(row[3]).decode()
            category = f"[{row[4]}]" if row[4] else ""
            print(f"ID: {row[0]} | {row[1]} {category}")
            print(f"  Username: {row[2]}")
            print(f"  Password: {password_display}")
            print(f"  Created: {row[5]}")
            print("-" * 80)

    def search_passwords(self, query: str):
        """Search passwords by service, username, or category"""
        if not self.cipher:
            print("❌ Password manager is locked. Please unlock first.")
            return

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, service, username, password, category, notes, url
            FROM passwords
            WHERE service LIKE ? OR username LIKE ? OR category LIKE ? OR notes LIKE ?
        ''', (f'%{query}%', f'%{query}%', f'%{query}%', f'%{query}%'))

        results = cursor.fetchall()
        conn.close()

        if not results:
            print(f"🔍 No results found for '{query}'")
            return

        print(f"\n🔍 Search Results for '{query}' ({len(results)} found):")
        print("=" * 80)

        for row in results:
            decrypted_password = self.cipher.decrypt(row[3]).decode()
            category = f"[{row[4]}]" if row[4] else ""
            print(f"ID: {row[0]} | {row[1]} {category}")
            print(f"  Username: {row[2]}")
            print(f"  Password: ••••••••")
            if row[6]:  # URL
                print(f"  URL: {row[6]}")
            print("-" * 80)

    def update_password(self, entry_id: int, new_password: str):
        """Update an existing password"""
        if not self.cipher:
            print("❌ Password manager is locked. Please unlock first.")
            return False

        encrypted_password = self.cipher.encrypt(new_password.encode())

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            UPDATE passwords
            SET password = ?, modified_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (encrypted_password, entry_id))

        if cursor.rowcount == 0:
            print(f"❌ No password found with ID {entry_id}")
            conn.close()
            return False

        conn.commit()
        conn.close()

        print(f"✅ Password updated successfully!")
        return True

    def delete_password(self, entry_id: int):
        """Delete a password entry"""
        if not self.cipher:
            print("❌ Password manager is locked. Please unlock first.")
            return False

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Get service name before deleting
        cursor.execute('SELECT service FROM passwords WHERE id = ?', (entry_id,))
        result = cursor.fetchone()

        if not result:
            print(f"❌ No password found with ID {entry_id}")
            conn.close()
            return False

        service = result[0]

        cursor.execute('DELETE FROM passwords WHERE id = ?', (entry_id,))
        conn.commit()
        conn.close()

        print(f"✅ Password for '{service}' deleted successfully!")
        return True

    def generate_password(self, length: int = 16, use_symbols: bool = True,
                         use_numbers: bool = True, use_uppercase: bool = True) -> str:
        """Generate a secure random password"""
        chars = string.ascii_lowercase

        if use_uppercase:
            chars += string.ascii_uppercase
        if use_numbers:
            chars += string.digits
        if use_symbols:
            chars += string.punctuation

        # Ensure password has at least one of each selected type
        password = []
        if use_uppercase:
            password.append(secrets.choice(string.ascii_uppercase))
        if use_numbers:
            password.append(secrets.choice(string.digits))
        if use_symbols:
            password.append(secrets.choice(string.punctuation))

        # Fill the rest randomly
        password.extend(secrets.choice(chars) for _ in range(length - len(password)))

        # Shuffle to avoid predictable patterns
        password_list = list(password)
        secrets.SystemRandom().shuffle(password_list)

        return ''.join(password_list)

    def check_password_strength(self, password: str) -> dict:
        """Check password strength and provide score"""
        score = 0
        feedback = []

        # Length check
        if len(password) >= 12:
            score += 2
        elif len(password) >= 8:
            score += 1
        else:
            feedback.append("Password should be at least 12 characters")

        # Character variety checks
        if any(c.isupper() for c in password):
            score += 1
        else:
            feedback.append("Add uppercase letters")

        if any(c.islower() for c in password):
            score += 1
        else:
            feedback.append("Add lowercase letters")

        if any(c.isdigit() for c in password):
            score += 1
        else:
            feedback.append("Add numbers")

        if any(c in string.punctuation for c in password):
            score += 2
        else:
            feedback.append("Add special characters")

        # Determine strength
        if score >= 6:
            strength = "STRONG 💪"
        elif score >= 4:
            strength = "MODERATE ⚠️"
        else:
            strength = "WEAK ❌"

        return {
            'score': score,
            'max_score': 7,
            'strength': strength,
            'feedback': feedback
        }

    def export_to_json(self, filepath: str, include_passwords: bool = False):
        """Export passwords to JSON (encrypted passwords unless specified)"""
        if not self.cipher:
            print("❌ Password manager is locked. Please unlock first.")
            return False

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('SELECT id, service, username, password, category, notes, url, created_at FROM passwords')
        results = cursor.fetchall()
        conn.close()

        export_data = []
        for row in results:
            password = self.cipher.decrypt(row[3]).decode() if include_passwords else "ENCRYPTED"
            export_data.append({
                'id': row[0],
                'service': row[1],
                'username': row[2],
                'password': password,
                'category': row[4],
                'notes': row[5],
                'url': row[6],
                'created_at': row[7]
            })

        with open(filepath, 'w') as f:
            json.dump(export_data, f, indent=2)

        print(f"✅ Exported {len(export_data)} passwords to {filepath}")
        return True


def main():
    """Main CLI interface"""
    pm = PasswordManager()
    pm.initialize_database()

    print("\n" + "="*60)
    print("🔐  PROFESSIONAL PASSWORD MANAGER")
    print("="*60)

    # Check if master password exists
    conn = sqlite3.connect(pm.db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM master')
    has_master = cursor.fetchone()[0] > 0
    conn.close()

    if not has_master:
        print("\n⚠️  First time setup - Please create a master password")
        print("This password will encrypt all your stored passwords.")
        print("⚠️  IMPORTANT: If you forget this password, your data cannot be recovered!\n")

        while True:
            master_pwd = getpass.getpass("Enter master password: ")
            confirm_pwd = getpass.getpass("Confirm master password: ")

            if master_pwd != confirm_pwd:
                print("❌ Passwords don't match. Try again.\n")
                continue

            if len(master_pwd) < 8:
                print("❌ Master password must be at least 8 characters.\n")
                continue

            pm.set_master_password(master_pwd)
            break

    # Unlock password manager
    print("\n🔓 Please unlock your password manager")
    attempts = 0
    while attempts < 3:
        master_pwd = getpass.getpass("Master password: ")
        if pm.unlock(master_pwd):
            break
        attempts += 1
        if attempts < 3:
            print(f"Try again ({3 - attempts} attempts remaining)")

    if attempts >= 3:
        print("❌ Too many failed attempts. Exiting.")
        sys.exit(1)

    # Main menu loop
    while True:
        print("\n" + "="*60)
        print("MENU:")
        print("  1. Add new password")
        print("  2. Get password")
        print("  3. List all passwords")
        print("  4. Search passwords")
        print("  5. Update password")
        print("  6. Delete password")
        print("  7. Generate secure password")
        print("  8. Check password strength")
        print("  9. Export to JSON")
        print("  0. Exit")
        print("="*60)

        choice = input("\nEnter your choice: ").strip()

        if choice == '1':
            # Add password
            print("\n➕ ADD NEW PASSWORD")
            service = input("Service name (e.g., Gmail, GitHub): ").strip()
            username = input("Username/Email: ").strip()

            gen_choice = input("Generate password? (y/n): ").lower()
            if gen_choice == 'y':
                length = input("Password length (default 16): ").strip()
                length = int(length) if length.isdigit() else 16
                password = pm.generate_password(length)
                print(f"Generated password: {password}")
                try:
                    pyperclip.copy(password)
                    print("📋 Password copied to clipboard!")
                except:
                    pass
            else:
                password = getpass.getpass("Password: ")

                # Check strength
                strength = pm.check_password_strength(password)
                print(f"Password strength: {strength['strength']} ({strength['score']}/{strength['max_score']})")
                if strength['feedback']:
                    print("Suggestions:", ", ".join(strength['feedback']))

            category = input("Category (optional): ").strip()
            url = input("URL (optional): ").strip()
            notes = input("Notes (optional): ").strip()

            pm.add_password(service, username, password, category, notes, url)

        elif choice == '2':
            # Get password
            print("\n🔍 GET PASSWORD")
            service = input("Service name: ").strip()
            results = pm.get_password(service)

            if results:
                print(f"\n✅ Found {len(results)} result(s):")
                for i, result in enumerate(results, 1):
                    print(f"\n--- Result {i} ---")
                    print(f"Service: {result['service']}")
                    print(f"Username: {result['username']}")
                    print(f"Password: {result['password']}")
                    if result['category']:
                        print(f"Category: {result['category']}")
                    if result['url']:
                        print(f"URL: {result['url']}")
                    if result['notes']:
                        print(f"Notes: {result['notes']}")

                    # Copy to clipboard
                    if len(results) == 1:
                        try:
                            pyperclip.copy(result['password'])
                            print("📋 Password copied to clipboard!")
                        except:
                            pass
            else:
                print(f"❌ No password found for '{service}'")

        elif choice == '3':
            # List all
            print("\n📋 LIST ALL PASSWORDS")
            show = input("Show passwords? (y/n): ").lower() == 'y'
            pm.list_all_passwords(show_passwords=show)

        elif choice == '4':
            # Search
            print("\n🔍 SEARCH PASSWORDS")
            query = input("Search query: ").strip()
            pm.search_passwords(query)

        elif choice == '5':
            # Update password
            print("\n✏️  UPDATE PASSWORD")
            entry_id = input("Entry ID: ").strip()
            if entry_id.isdigit():
                new_password = getpass.getpass("New password: ")
                pm.update_password(int(entry_id), new_password)
            else:
                print("❌ Invalid ID")

        elif choice == '6':
            # Delete password
            print("\n🗑️  DELETE PASSWORD")
            entry_id = input("Entry ID: ").strip()
            if entry_id.isdigit():
                confirm = input(f"Are you sure you want to delete entry {entry_id}? (yes/no): ")
                if confirm.lower() == 'yes':
                    pm.delete_password(int(entry_id))
            else:
                print("❌ Invalid ID")

        elif choice == '7':
            # Generate password
            print("\n🎲 GENERATE SECURE PASSWORD")
            length = input("Length (default 16): ").strip()
            length = int(length) if length.isdigit() and int(length) > 0 else 16

            password = pm.generate_password(length)
            print(f"\n✅ Generated password: {password}")

            strength = pm.check_password_strength(password)
            print(f"Strength: {strength['strength']} ({strength['score']}/{strength['max_score']})")

            try:
                pyperclip.copy(password)
                print("📋 Password copied to clipboard!")
            except:
                print("⚠️  Could not copy to clipboard")

        elif choice == '8':
            # Check password strength
            print("\n💪 CHECK PASSWORD STRENGTH")
            password = getpass.getpass("Enter password to check: ")

            strength = pm.check_password_strength(password)
            print(f"\nStrength: {strength['strength']}")
            print(f"Score: {strength['score']}/{strength['max_score']}")

            if strength['feedback']:
                print("\nSuggestions to improve:")
                for suggestion in strength['feedback']:
                    print(f"  • {suggestion}")

        elif choice == '9':
            # Export
            print("\n💾 EXPORT TO JSON")
            filepath = input("Export filepath (default: passwords_export.json): ").strip()
            if not filepath:
                filepath = "passwords_export.json"

            include_pwd = input("Include passwords in plain text? (y/n): ").lower() == 'y'
            if include_pwd:
                print("⚠️  WARNING: Passwords will be exported in PLAIN TEXT!")
                confirm = input("Are you sure? (yes/no): ")
                if confirm.lower() != 'yes':
                    include_pwd = False

            pm.export_to_json(filepath, include_passwords=include_pwd)

        elif choice == '0':
            print("\n👋 Goodbye! Your passwords are safely encrypted.")
            break

        else:
            print("❌ Invalid choice. Please try again.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
