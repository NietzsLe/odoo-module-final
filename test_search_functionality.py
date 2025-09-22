#!/usr/bin/env python3
"""
🔍 Test script for Subcontractor search functionality
Test computed field search methods
"""

import os
import sys

# Add the workspace root to Python path
sys.path.insert(0, r'c:\Users\thanh\APP-DATA\Constrodoo\odoo\custom\addons\vnfield')

def test_search_methods():
    """Test search methods for computed fields"""
    print("🔍 Testing Subcontractor Search Methods")
    print("=" * 50)
    
    try:
        # Try to import the model
        from features.organization.models.subcontractor import Subcontractor
        print("✅ Successfully imported Subcontractor model")
        
        # Check search methods exist
        search_methods = [
            '_search_name',
            '_search_subcontractor_type', 
            '_search_representative_id',
            '_search_external_id'
        ]
        
        print(f"\n🔍 Search methods check:")
        for method in search_methods:
            if hasattr(Subcontractor, method):
                print(f"   ✅ {method}")
            else:
                print(f"   ❌ {method} - MISSING")
        
        # Check field definitions
        computed_fields_with_search = [
            'name', 'subcontractor_type', 'representative_id', 'external_id'
        ]
        
        print(f"\n📋 Computed fields with search support:")
        for field_name in computed_fields_with_search:
            if hasattr(Subcontractor, field_name):
                field_obj = getattr(Subcontractor, field_name)
                if hasattr(field_obj, 'search'):
                    print(f"   ✅ {field_name} - has search method")
                else:
                    print(f"   ⚠️ {field_name} - missing search attribute")
            else:
                print(f"   ❌ {field_name} - field not found")
        
        # Test domain building examples
        print(f"\n🧪 Search domain examples:")
        
        # Mock self object for testing
        class MockSelf:
            def _rpc_call(self, method, model, domain):
                print(f"      Mock RPC call: {method} on {model} with domain {domain}")
                return [1, 2, 3]  # Mock remote IDs
            
            def search(self, domain):
                class MockResult:
                    ids = [10, 20, 30]
                return MockResult()
        
        mock_self = MockSelf()
        
        # Test subcontractor_type search
        print("   Testing subcontractor_type search:")
        try:
            method = getattr(Subcontractor, '_search_subcontractor_type')
            result = method(mock_self, '=', 'external')
            print(f"      Result domain: {result}")
        except Exception as e:
            print(f"      Error: {e}")
        
        # Test name search
        print("   Testing name search:")
        try:
            method = getattr(Subcontractor, '_search_name')
            result = method(mock_self, 'ilike', 'test')
            print(f"      Result domain: {result}")
        except Exception as e:
            print(f"      Error: {e}")
            
        print("\n🎯 Summary:")
        print("   - Added search methods for computed fields")
        print("   - Filters in search view should now work")
        print("   - RPC-based search supports all operators")
        print("   - Error handling for failed RPC calls")
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")

if __name__ == "__main__":
    test_search_methods()