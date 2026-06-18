#!/usr/bin/env python3
"""
Backup script for Makler CRM
Usage: python scripts/backup.py
"""
import os
import subprocess
from datetime import datetime

BACKUP_DIR = os.getenv("BACKUP_DIR", "/app/backups")
DB_NAME = os.getenv("DB_NAME", "makler_crm")
DB_USER = os.getenv("DB_USER", "makler")
DB_HOST = os.getenv("DB_HOST", "postgres")

os.makedirs(BACKUP_DIR, exist_ok=True)

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_file = os.path.join(BACKUP_DIR, f"makler_backup_{timestamp}.sql")

print(f"📦 Backup yaradılır: {backup_file}")

try:
    subprocess.run(
        [
            "pg_dump",
            "-h", DB_HOST,
            "-U", DB_USER,
            "-d", DB_NAME,
            "-f", backup_file,
            "--no-owner",
            "--no-acl"
        ],
        check=True,
        env={**os.environ, "PGPASSWORD": os.getenv("DB_PASSWORD", "makler123")}
    )
    print("✅ Backup uğurla yaradıldı!")
except Exception as e:
    print(f"❌ Backup xətası: {e}")
