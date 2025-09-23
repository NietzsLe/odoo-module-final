#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Simple script to clear Python cache files for sync_request module
"""

import os
import glob

cache_dir = r"c:\Users\thanh\APP-DATA\Constrodoo\odoo\custom\addons\vnfield\features\shared\models\__pycache__"
pattern = os.path.join(cache_dir, "sync_request.cpython-*.pyc")

print(f"Looking for cache files: {pattern}")
cache_files = glob.glob(pattern)

if cache_files:
    print(f"Found {len(cache_files)} cache files:")
    for file in cache_files:
        print(f"  - {file}")
        try:
            os.remove(file)
            print(f"    ✅ Deleted: {file}")
        except Exception as e:
            print(f"    ❌ Failed to delete {file}: {e}")
else:
    print("No cache files found")

print("Cache cleanup completed!")