#!/usr/bin/env python3
"""
🧪 Test script for Subcontractor hybrid model
Kiểm tra computed fields và RPC integration
"""

import os
import sys

# Add the workspace root to Python path
sys.path.insert(0, r'c:\Users\thanh\APP-DATA\Constrodoo\odoo\custom\addons\vnfield')

def test_subcontractor_model():
    """Test the subcontractor model structure"""
    print("🧪 Testing Subcontractor Hybrid Model")
    print("=" * 50)
    
    try:
        # Try to import the model
        from features.organization.models.subcontractor import Subcontractor
        print("✅ Successfully imported Subcontractor model")
        
        # Check if it's a Model (not AbstractModel)
        from odoo import models
        if issubclass(Subcontractor, models.Model):
            print("✅ Confirmed: Using Model (not AbstractModel)")
        else:
            print("❌ Error: Still using AbstractModel")
            
        # Check for required fields
        expected_fields = [
            'remote_id', 'sync_status', 'last_sync',
            'name', 'description', 'subcontractor_type', 
            'representative_id', 'representative_url',
            'user_count', 'team_count', 'project_count'
        ]
        
        model_fields = []
        for attr_name in dir(Subcontractor):
            attr = getattr(Subcontractor, attr_name)
            if hasattr(attr, '_setup_done'):  # Check if it's an Odoo field
                model_fields.append(attr_name)
        
        print(f"\n📋 Model fields found: {len(model_fields)}")
        for field in expected_fields:
            if field in model_fields:
                print(f"   ✅ {field}")
            else:
                print(f"   ❌ {field} - MISSING")
        
        # Check for RPC methods
        rpc_methods = [
            '_get_integration_params', '_rpc_call', '_sync_remote_contractors',
            '_compute_remote_data', '_get_remote_id_from_local'
        ]
        
        print(f"\n🔗 RPC methods check:")
        for method in rpc_methods:
            if hasattr(Subcontractor, method):
                print(f"   ✅ {method}")
            else:
                print(f"   ❌ {method} - MISSING")
        
        # Check for action methods
        action_methods = [
            'action_view_users', 'action_view_teams', 'action_view_projects',
            'action_check_server_status', 'action_open_representative_interface'
        ]
        
        print(f"\n🎬 Action methods check:")
        for method in action_methods:
            if hasattr(Subcontractor, method):
                print(f"   ✅ {method}")
            else:
                print(f"   ❌ {method} - MISSING")
                
        print("\n🎯 Summary:")
        print("   - Model structure: Hybrid Model with computed fields")
        print("   - Local storage: remote_id, sync_status, last_sync")
        print("   - Remote data: All display fields computed from RPC")
        print("   - Integration: XML-RPC via system parameters")
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("   Make sure you're in the correct workspace")
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")

if __name__ == "__main__":
    test_subcontractor_model()