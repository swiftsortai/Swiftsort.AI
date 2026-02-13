#!/usr/bin/env python3
"""
Database Migration Script - Fix table names
Run this if you want to keep existing data
"""

import os
import sqlite3
import shutil
from datetime import datetime

print("🚀 Migrating SwiftSort.AI Database...")
print("="*60)

# Backup original database
db_path = 'database/swiftsort.db'
backup_path = f'database/swiftsort_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db'

if os.path.exists(db_path):
    shutil.copy2(db_path, backup_path)
    print(f"✅ Created backup: {backup_path}")
    
    # Connect to database and rename tables
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Rename login history table
        cursor.execute("ALTER TABLE 'login history' RENAME TO login_history")
        print("✅ Renamed 'login history' → login_history")
    except sqlite3.OperationalError:
        print("⚠️  Table 'login history' not found or already renamed")
    
    try:
        # Rename email triage rules table
        cursor.execute("ALTER TABLE 'email_triage rules' RENAME TO email_triage_rules")
        print("✅ Renamed 'email_triage rules' → email_triage_rules")
    except sqlite3.OperationalError:
        print("⚠️  Table 'email_triage rules' not found or already renamed")
    
    conn.commit()
    conn.close()
    print("\n✅ Migration completed successfully!")
else:
    print("❌ Database file not found. Run create_database.py first.")

print("\n📋 Next steps:")
print("1. Update your models.py with correct table names")
print("2. Restart your Flask application")
print("3. Verify the fix with: python app.py")