#!/usr/bin/env python
"""
Add strength columns to medicines tables across system databases.
Safe to run multiple times.
"""
import os
import sqlite3

ROOT = os.path.abspath(os.path.dirname(__file__))
DB_PATHS = [
    os.path.join(ROOT, 'shopkeeper_system', 'database', 'pharmacy.db'),
    os.path.join(ROOT, 'pharmacy_system', 'database', 'pharmacy.db'),
    os.path.join(ROOT, 'admin_system', 'database', 'pharmacy.db'),
]


def add_columns(db_path):
    if not os.path.exists(db_path):
        print(f"- Skipping (missing): {db_path}")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(medicines)")
    columns = {row[1] for row in cursor.fetchall()}

    if 'strength_value' not in columns:
        cursor.execute("ALTER TABLE medicines ADD COLUMN strength_value REAL")
        print(f"- Added strength_value to {db_path}")
    else:
        print(f"- strength_value already exists in {db_path}")

    if 'strength_unit' not in columns:
        cursor.execute("ALTER TABLE medicines ADD COLUMN strength_unit VARCHAR(20)")
        print(f"- Added strength_unit to {db_path}")
    else:
        print(f"- strength_unit already exists in {db_path}")

    conn.commit()
    conn.close()


if __name__ == '__main__':
    print("Updating medicines schema for strength columns...")
    for path in DB_PATHS:
        add_columns(path)
    print("Done.")
