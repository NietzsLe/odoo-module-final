#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script to verify the sync_request.py fixes for the ensure_one() error
"""

# This would be run in Odoo shell to test the methods
test_code = """
# Test the action_archive and toggle_active methods with multiple records

# 1. Create multiple sync request records for testing
sync_requests = env['vnfield.sync.request'].create([
    {
        'activity_name': 'Test Archive 1',
        'description': 'Test record 1 for archive functionality',
        'state': 'draft',
    },
    {
        'activity_name': 'Test Archive 2', 
        'description': 'Test record 2 for archive functionality',
        'state': 'draft',
    },
    {
        'activity_name': 'Test Archive 3',
        'description': 'Test record 3 for archive functionality', 
        'state': 'draft',
    },
    {
        'activity_name': 'Test Archive 4',
        'description': 'Test record 4 for archive functionality',
        'state': 'draft',
    }
])

print(f"Created {len(sync_requests)} test records: {sync_requests.ids}")
print(f"Initial active states: {[r.active for r in sync_requests]}")

# 2. Test action_archive with multiple records (this was causing the error)
try:
    result = sync_requests.action_archive()
    print(f"✅ action_archive() succeeded with result: {result}")
    print(f"Active states after action_archive: {[r.active for r in sync_requests]}")
except Exception as e:
    print(f"❌ action_archive() failed: {e}")

# 3. Test toggle_active to reactivate them
try:
    result = sync_requests.toggle_active()
    print(f"✅ toggle_active() succeeded with result: {result}")
    print(f"Active states after toggle_active: {[r.active for r in sync_requests]}")
except Exception as e:
    print(f"❌ toggle_active() failed: {e}")

# 4. Test with single record (should also work)
single_record = sync_requests[0]
try:
    result = single_record.action_archive()
    print(f"✅ Single record action_archive() succeeded: {result}")
    print(f"Single record active state: {single_record.active}")
except Exception as e:
    print(f"❌ Single record action_archive() failed: {e}")

# 5. Cleanup - delete test records
sync_requests.unlink()
print("✅ Test records cleaned up")
print("🎉 All tests completed!")
"""

print("To test the fix, run this code in Odoo shell:")
print("=" * 60)
print(test_code)
print("=" * 60)
print("\nAlternatively, use the web interface to select multiple sync request records")
print("and click the Archive button to verify the fix works.")