# -*- coding: utf-8 -*-
"""
🔍 REMOTE REQUIREMENT VALIDATION SCRIPT

Script để validate syntax và indentation của remote_requirement.py
"""

import ast
import sys

def validate_python_file(file_path):
    """Validate Python file syntax and indentation"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Parse AST to check syntax
        ast.parse(content)
        
        print("✅ Syntax validation PASSED")
        print("✅ Indentation validation PASSED")
        print("✅ File structure is VALID")
        
        # Count lines
        lines = content.split('\n')
        print(f"📊 Total lines: {len(lines)}")
        
        # Check for common issues
        issues = []
        for i, line in enumerate(lines, 1):
            if line.strip().endswith('\\'):
                issues.append(f"Line {i}: Backslash continuation")
            if '\t' in line:
                issues.append(f"Line {i}: Tab character found (use spaces)")
                
        if issues:
            print("⚠️  POTENTIAL ISSUES:")
            for issue in issues[:5]:  # Show first 5 issues
                print(f"   {issue}")
        else:
            print("✅ No common issues found")
            
        return True
        
    except SyntaxError as e:
        print(f"❌ SYNTAX ERROR: {e}")
        print(f"   File: {e.filename}")
        print(f"   Line: {e.lineno}")
        print(f"   Text: {e.text}")
        return False
        
    except IndentationError as e:
        print(f"❌ INDENTATION ERROR: {e}")
        print(f"   File: {e.filename}")
        print(f"   Line: {e.lineno}")
        return False
        
    except Exception as e:
        print(f"❌ VALIDATION ERROR: {e}")
        return False

if __name__ == '__main__':
    file_path = r"c:\Users\thanh\APP-DATA\Constrodoo\odoo\custom\addons\vnfield\features\market\models\remote_requirement.py"
    
    print("🔍 VALIDATING REMOTE REQUIREMENT MODEL")
    print("=" * 50)
    print(f"File: {file_path}")
    print("-" * 50)
    
    success = validate_python_file(file_path)
    
    print("-" * 50)
    if success:
        print("🎉 VALIDATION COMPLETED SUCCESSFULLY!")
        print("✅ The file is ready for Odoo import")
    else:
        print("💥 VALIDATION FAILED!")
        print("❌ Please fix the errors before running Odoo")
        
    print("=" * 50)