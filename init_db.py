#!/usr/bin/env python3
"""
Database initialization script for Render deployment.
Run this after the database service is created.
"""

import os
from database import create_tables, create_default_admin

if __name__ == "__main__":
    try:
        print("Initializing database...")
        create_tables()
        create_default_admin()
        print("✅ Database initialized successfully!")
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        print("Make sure the database service is running and environment variables are set correctly.")