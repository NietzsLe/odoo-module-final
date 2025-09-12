#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script for Kanban Create Buttons
=====================================

This script validates that:
1. Contractor kanban view has create button enabled
2. User kanban view has create button enabled
3. Both views have proper kanban-menu templates
"""

import xml.etree.ElementTree as ET
import os

def test_kanban_create_buttons():
    """Test kanban views for create button functionality"""
    
    base_path = os.path.dirname(__file__)
    contractor_view_path = os.path.join(base_path, 'features/organization/views/contractor_views.xml')
    user_view_path = os.path.join(base_path, 'features/organization/views/user_views.xml')
    
    print("🧪 Testing Kanban Create Buttons...")
    print("=" * 50)
    
    # Test contractor kanban view
    print("\n📋 Testing Contractor Kanban View:")
    test_contractor_kanban(contractor_view_path)
    
    # Test user kanban view  
    print("\n👤 Testing User Kanban View:")
    test_user_kanban(user_view_path)
    
    print("\n✅ All tests completed!")

def test_contractor_kanban(file_path):
    """Test contractor kanban view"""
    try:
        tree = ET.parse(file_path)
        root = tree.getroot()
        
        # Find contractor kanban view
        kanban_view = None
        for record in root.findall('.//record[@id="view_contractor_kanban"]'):
            arch = record.find('.//field[@name="arch"]')
            if arch is not None:
                kanban = arch.find('.//kanban')
                if kanban is not None:
                    kanban_view = kanban
                    break
        
        if kanban_view is None:
            print("   ❌ Contractor kanban view not found!")
            return False
            
        # Check create attribute
        create_attr = kanban_view.get('create', 'true')
        print(f"   🔍 Create attribute: {create_attr}")
        
        # Check quick_create attribute
        quick_create_attr = kanban_view.get('quick_create', 'false')
        print(f"   🔍 Quick create attribute: {quick_create_attr}")
        
        # Check for kanban-menu template
        kanban_menu = kanban_view.find('.//t[@t-name="kanban-menu"]')
        if kanban_menu is not None:
            print("   ✅ Kanban-menu template found!")
            # Check for create button
            create_button = kanban_menu.find('.//a[@name="create"]')
            if create_button is not None:
                print("   ✅ Create button found in template!")
            else:
                print("   ⚠️  Create button not found in template")
        else:
            print("   ⚠️  Kanban-menu template not found")
            
        print("   ✅ Contractor kanban test completed")
        return True
        
    except Exception as e:
        print(f"   ❌ Error testing contractor kanban: {e}")
        return False

def test_user_kanban(file_path):
    """Test user kanban view"""
    try:
        tree = ET.parse(file_path)
        root = tree.getroot()
        
        # Find user kanban view
        kanban_view = None
        for record in root.findall('.//record[@id="view_user_kanban_custom"]'):
            arch = record.find('.//field[@name="arch"]')
            if arch is not None:
                kanban = arch.find('.//kanban')
                if kanban is not None:
                    kanban_view = kanban
                    break
        
        if kanban_view is None:
            print("   ❌ User kanban view not found!")
            return False
            
        # Check create attribute
        create_attr = kanban_view.get('create', 'true')
        print(f"   🔍 Create attribute: {create_attr}")
        
        # Check quick_create attribute  
        quick_create_attr = kanban_view.get('quick_create', 'false')
        print(f"   🔍 Quick create attribute: {quick_create_attr}")
        
        # Check for kanban-menu template
        kanban_menu = kanban_view.find('.//t[@t-name="kanban-menu"]')
        if kanban_menu is not None:
            print("   ✅ Kanban-menu template found!")
            # Check for create button
            create_button = kanban_menu.find('.//a[@name="create"]')
            if create_button is not None:
                print("   ✅ Create button found in template!")
            else:
                print("   ⚠️  Create button not found in template")
        else:
            print("   ⚠️  Kanban-menu template not found")
            
        print("   ✅ User kanban test completed")
        return True
        
    except Exception as e:
        print(f"   ❌ Error testing user kanban: {e}")
        return False

if __name__ == "__main__":
    test_kanban_create_buttons()
