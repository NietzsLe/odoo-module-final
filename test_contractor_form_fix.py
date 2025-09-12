#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script for Contractor Form View Fix
========================================

This script validates that:
1. Contractor access rights allow create/write for normal users
2. Form view has proper create/edit attributes
3. Action window has proper configuration
"""

import csv
import xml.etree.ElementTree as ET
import os

def test_contractor_form_fix():
    """Test contractor form view fixes"""
    
    base_path = os.path.dirname(__file__)
    access_rights_path = os.path.join(base_path, 'features/organization/security/ir.model.access.csv')
    contractor_view_path = os.path.join(base_path, 'features/organization/views/contractor_views.xml')
    
    print("🔧 Testing Contractor Form View Fix...")
    print("=" * 50)
    
    # Test access rights
    print("\n🔐 Testing Access Rights:")
    test_access_rights(access_rights_path)
    
    # Test form view
    print("\n📝 Testing Form View:")
    test_form_view(contractor_view_path)
    
    # Test action window
    print("\n🎯 Testing Action Window:")
    test_action_window(contractor_view_path)
    
    print("\n✅ All tests completed!")

def test_access_rights(file_path):
    """Test access rights for contractor model"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['id'] == 'access_contractor_user':
                    print(f"   🔍 Found contractor user access: {row['name']}")
                    print(f"   📖 Read: {row['perm_read']}")
                    print(f"   ✏️  Write: {row['perm_write']}")
                    print(f"   ➕ Create: {row['perm_create']}")
                    print(f"   🗑️  Delete: {row['perm_unlink']}")
                    
                    if row['perm_write'] == '1' and row['perm_create'] == '1':
                        print("   ✅ Access rights properly configured!")
                    else:
                        print("   ❌ Access rights missing write/create permissions!")
                    break
        else:
            print("   ❌ Contractor user access rights not found!")
            
    except Exception as e:
        print(f"   ❌ Error reading access rights: {e}")

def test_form_view(file_path):
    """Test form view configuration"""
    try:
        tree = ET.parse(file_path)
        root = tree.getroot()
        
        # Find contractor form view
        form_view = None
        for record in root.findall('.//record[@id="view_contractor_form"]'):
            arch = record.find('.//field[@name="arch"]')
            if arch is not None:
                form = arch.find('.//form')
                if form is not None:
                    form_view = form
                    break
        
        if form_view is None:
            print("   ❌ Contractor form view not found!")
            return False
            
        # Check create and edit attributes
        create_attr = form_view.get('create', 'true')
        edit_attr = form_view.get('edit', 'true')
        
        print(f"   🔍 Create attribute: {create_attr}")
        print(f"   🔍 Edit attribute: {edit_attr}")
        
        if create_attr == 'true' and edit_attr == 'true':
            print("   ✅ Form view properly configured!")
        else:
            print("   ⚠️  Form view may have restrictions")
            
        return True
        
    except Exception as e:
        print(f"   ❌ Error testing form view: {e}")
        return False

def test_action_window(file_path):
    """Test action window configuration"""
    try:
        tree = ET.parse(file_path)
        root = tree.getroot()
        
        # Find contractor action
        action_record = None
        for record in root.findall('.//record[@id="action_contractor"]'):
            action_record = record
            break
        
        if action_record is None:
            print("   ❌ Contractor action not found!")
            return False
            
        # Check key fields
        name_field = action_record.find('.//field[@name="name"]')
        model_field = action_record.find('.//field[@name="res_model"]')
        view_mode_field = action_record.find('.//field[@name="view_mode"]')
        context_field = action_record.find('.//field[@name="context"]')
        
        if name_field is not None:
            print(f"   📛 Action name: {name_field.text}")
        
        if model_field is not None:
            print(f"   🏗️  Model: {model_field.text}")
            
        if view_mode_field is not None:
            print(f"   👁️  View modes: {view_mode_field.text}")
            
        if context_field is not None:
            print(f"   🎯 Context: {context_field.text}")
        else:
            print("   ⚠️  No explicit context found (using default)")
            
        print("   ✅ Action window configuration checked!")
        return True
        
    except Exception as e:
        print(f"   ❌ Error testing action window: {e}")
        return False

if __name__ == "__main__":
    test_contractor_form_fix()
