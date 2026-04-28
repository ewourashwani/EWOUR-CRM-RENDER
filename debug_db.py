#!/usr/bin/env python3
"""
Debug script to check Railway environment variables.
Run this in Railway shell to see what DB vars are available.
"""

import os

print("=== Railway Environment Variables ===")
print(f"MYSQLHOST: {os.environ.get('MYSQLHOST', 'NOT SET')}")
print(f"MYSQLUSER: {os.environ.get('MYSQLUSER', 'NOT SET')}")
print(f"MYSQLPASSWORD: {os.environ.get('MYSQLPASSWORD', 'NOT SET')}")
print(f"MYSQLDATABASE: {os.environ.get('MYSQLDATABASE', 'NOT SET')}")
print(f"MYSQLPORT: {os.environ.get('MYSQLPORT', 'NOT SET')}")

print("\n=== Alternative names ===")
print(f"MYSQL_HOST: {os.environ.get('MYSQL_HOST', 'NOT SET')}")
print(f"MYSQL_USER: {os.environ.get('MYSQL_USER', 'NOT SET')}")
print(f"MYSQL_PASSWORD: {os.environ.get('MYSQL_PASSWORD', 'NOT SET')}")
print(f"MYSQL_DATABASE: {os.environ.get('MYSQL_DATABASE', 'NOT SET')}")
print(f"MYSQL_PORT: {os.environ.get('MYSQL_PORT', 'NOT SET')}")

print("\n=== Custom DB vars ===")
print(f"DB_HOST: {os.environ.get('DB_HOST', 'NOT SET')}")
print(f"DB_USER: {os.environ.get('DB_USER', 'NOT SET')}")
print(f"DB_PASSWORD: {os.environ.get('DB_PASSWORD', 'NOT SET')}")
print(f"DB_NAME: {os.environ.get('DB_NAME', 'NOT SET')}")
print(f"DB_PORT: {os.environ.get('DB_PORT', 'NOT SET')}")

print("\n=== All env vars containing 'MYSQL' or 'DB' ===")
for key, value in os.environ.items():
    if 'MYSQL' in key.upper() or 'DB_' in key.upper():
        print(f"{key}: {value}")

print("\n=== Testing database connection ===")
try:
    from database import get_db_connection
    conn = get_db_connection()
    print("✅ Database connection successful!")
    conn.close()
except Exception as e:
    print(f"❌ Database connection failed: {e}")
    print("This is expected locally - Railway will have different env vars.")