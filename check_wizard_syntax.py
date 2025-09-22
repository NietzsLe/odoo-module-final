# -*- coding: utf-8 -*-
"""
🔍 CONTRACTOR REPRESENTATIVE WIZARD - SYNTAX CHECKER

Script để kiểm tra syntax và field definitions trong wizard.
"""

import re
import ast

def check_wizard_syntax():
    """Check syntax and field definitions"""
    try:
        file_path = 'features/setting/wizards/contractor_representative_wizard.py'
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        print("🔍 CHECKING CONTRACTOR REPRESENTATIVE WIZARD SYNTAX")
        print("=" * 60)
        
        # Check basic Python syntax
        try:
            ast.parse(content)
            print("✅ Python syntax: VALID")
        except SyntaxError as e:
            print(f"❌ Python syntax error: {e}")
            return False
        
        # Extract field definitions
        field_pattern = r'(\w+)\s*=\s*fields\.(\w+)\s*\('
        field_matches = re.findall(field_pattern, content)
        
        print(f"\n📊 Found {len(field_matches)} field definitions:")
        for field_name, field_type in field_matches:
            print(f"  - {field_name}: fields.{field_type}")
        
        # Check for typos in integration_server_url
        integration_pattern = r'integration_\w*url'
        integration_matches = re.findall(integration_pattern, content)
        
        print(f"\n🔗 Integration URL field variations found:")
        for match in integration_matches:
            if match == 'integration_server_url':
                print(f"  ✅ {match} (CORRECT)")
            else:
                print(f"  ❌ {match} (TYPO - should be 'integration_server_url')")
        
        # Check for common field typos
        typo_patterns = [
            r'integration_serter_url',  # Missing 'v'
            r'integration_sever_url',   # Missing 'r'  
            r'integation_server_url',   # Missing 'r'
            r'intergration_server_url', # Extra 'r'
        ]
        
        print(f"\n🚨 Checking for common typos:")
        found_typos = False
        for pattern in typo_patterns:
            if re.search(pattern, content):
                print(f"  ❌ Found typo: {pattern}")
                found_typos = True
        
        if not found_typos:
            print("  ✅ No common typos found")
        
        # Check method definitions
        method_pattern = r'def\s+(\w+)\s*\('
        method_matches = re.findall(method_pattern, content)
        
        print(f"\n🔧 Found {len(method_matches)} method definitions:")
        for method in method_matches:
            print(f"  - {method}()")
        
        return True
        
    except Exception as e:
        print(f"❌ Error checking wizard syntax: {e}")
        return False

if __name__ == '__main__':
    check_wizard_syntax()