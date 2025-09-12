#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script for Odoo Domain Fix
===============================

This script validates that all domain terms using 'in' operator
are properly formatted with lists instead of strings or bare values.
"""

import xml.etree.ElementTree as ET
import re
import os

def test_domain_fixes():
    """Test domain fixes across view files"""
    
    base_path = os.path.dirname(__file__)
    view_files = [
        'features/project/views/project_invitation_views.xml',
        'features/project/views/project_views.xml',
        'features/organization/views/team_views.xml'
    ]
    
    print("🔧 Testing Odoo Domain Fixes...")
    print("=" * 50)
    
    all_passed = True
    
    for view_file in view_files:
        file_path = os.path.join(base_path, view_file)
        print(f"\n📁 Testing {view_file}:")
        
        if not test_view_file_domains(file_path):
            all_passed = False
    
    if all_passed:
        print("\n✅ All domain tests passed!")
    else:
        print("\n❌ Some domain tests failed!")
    
    return all_passed

def test_view_file_domains(file_path):
    """Test domains in a specific view file"""
    try:
        tree = ET.parse(file_path)
        root = tree.getroot()
        
        # Find all elements with domain attributes
        domain_elements = root.xpath('//*[@domain]')
        
        if not domain_elements:
            print("   ℹ️  No domain attributes found")
            return True
            
        print(f"   🔍 Found {len(domain_elements)} domain attributes")
        
        failed_tests = []
        
        for element in domain_elements:
            domain_str = element.get('domain', '')
            
            # Test for common problematic patterns
            issues = []
            
            # Check for 'in' with string instead of list - e.g., 'in', 'value'
            if re.search(r"'in',\s*'[^']*'[^]]", domain_str):
                issues.append("Uses string with 'in' operator instead of list")
            
            # Check for 'in' with bare uid instead of [uid]
            if re.search(r"'in',\s*uid\)", domain_str):
                issues.append("Uses bare uid with 'in' operator instead of [uid]")
                
            # Check for 'in' with tuple instead of list - e.g., ('a', 'b')
            if re.search(r"'in',\s*\([^][]*\)", domain_str):
                issues.append("Uses tuple with 'in' operator instead of list")
            
            if issues:
                failed_tests.append({
                    'element': element.tag,
                    'domain': domain_str,
                    'issues': issues
                })
            else:
                print(f"   ✅ Valid domain: {domain_str[:50]}...")
        
        if failed_tests:
            print(f"   ❌ Found {len(failed_tests)} problematic domains:")
            for test in failed_tests:
                print(f"      - {test['element']}: {test['issues']}")
                print(f"        Domain: {test['domain']}")
            return False
        else:
            print("   ✅ All domains are properly formatted!")
            return True
            
    except ET.ParseError as e:
        print(f"   ❌ XML parsing error: {e}")
        return False
    except Exception as e:
        print(f"   ❌ Error testing file: {e}")
        return False

def test_specific_fixes():
    """Test specific fixes we applied"""
    print("\n🎯 Testing Specific Fixes:")
    
    fixes = [
        {
            'file': 'features/project/views/project_invitation_views.xml',
            'description': 'Contractor type domain uses list instead of tuple',
            'pattern': r"'contractor_type',\s*'in',\s*\["
        },
        {
            'file': 'features/project/views/project_invitation_views.xml', 
            'description': 'User invitation filter uses [uid] instead of uid',
            'pattern': r"'invitee_contractor_id\.user_ids',\s*'in',\s*\[uid\]"
        },
        {
            'file': 'features/project/views/project_views.xml',
            'description': 'Project filters use [uid] instead of uid',
            'pattern': r"'\.user_ids',\s*'in',\s*\[uid\]"
        },
        {
            'file': 'features/organization/views/team_views.xml',
            'description': 'Team filter uses [uid] instead of uid',
            'pattern': r"'team_member_ids',\s*'in',\s*\[uid\]"
        }
    ]
    
    base_path = os.path.dirname(__file__)
    
    for fix in fixes:
        file_path = os.path.join(base_path, fix['file'])
        print(f"   🔍 {fix['description']}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            if re.search(fix['pattern'], content):
                print(f"   ✅ Fix confirmed in {fix['file']}")
            else:
                print(f"   ⚠️  Pattern not found in {fix['file']}")
                
        except Exception as e:
            print(f"   ❌ Error checking {fix['file']}: {e}")

if __name__ == "__main__":
    test_domain_fixes()
    test_specific_fixes()
