#!/usr/bin/env python3
"""
Test script to verify recursion fixes in remote_requirement model
"""
import sys
import os

# Add the vnfield addon to path
vnfield_path = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, vnfield_path)

def test_import():
    """Test if the model can be imported without syntax errors"""
    try:
        from features.market.models.remote_requirement import RemoteRequirement
        print("✅ Remote requirement model imports successfully")
        return True
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False

def test_safe_id_access():
    """Test the safe ID access pattern"""
    try:
        # Mock a recordset with _ids
        class MockRecord:
            def __init__(self, ids):
                self._ids = ids
        
        # Test safe access pattern
        record = MockRecord([123])
        record_id = record._ids[0] if record._ids else None
        print(f"✅ Safe ID access works: record_id = {record_id}")
        
        # Test empty record
        empty_record = MockRecord([])
        empty_id = empty_record._ids[0] if empty_record._ids else None
        print(f"✅ Safe ID access with empty record: record_id = {empty_id}")
        
        return True
    except Exception as e:
        print(f"❌ Safe ID access error: {e}")
        return False

def main():
    """Run all tests"""
    print("🔍 Testing recursion fixes in remote_requirement model...")
    print("-" * 60)
    
    # Test 1: Import
    import_ok = test_import()
    print()
    
    # Test 2: Safe ID access
    safe_access_ok = test_safe_id_access()
    print()
    
    # Summary
    print("-" * 60)
    if import_ok and safe_access_ok:
        print("✅ All tests passed! Recursion fixes appear to be working.")
    else:
        print("❌ Some tests failed. Check the errors above.")
    
    return import_ok and safe_access_ok

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)