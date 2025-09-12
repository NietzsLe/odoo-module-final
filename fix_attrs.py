#!/usr/bin/env python3
"""
Script để chuyển đổi attrs sang invisible syntax cho Odoo 17
"""
import re
import os
import glob

def convert_attrs_to_invisible(content):
    """Chuyển đổi attrs={'invisible': [condition]} sang invisible="condition" """
    
    # Pattern để match attrs với invisible condition
    pattern = r'attrs="{\s*[\'"]invisible[\'"]\s*:\s*\[\s*\((.*?)\)\s*\]\s*}"'
    
    def replace_condition(match):
        condition = match.group(1)
        # Chuyển đổi các condition Odoo cũ sang mới
        condition = condition.replace("'", "")
        condition = condition.replace('"', '')
        condition = condition.replace("!=", "!=")
        condition = condition.replace("not in", "not in")
        condition = condition.replace("=", "==")
        condition = condition.replace("===", "==")  # Fix double ==
        condition = condition.replace("!==", "!=")  # Fix != 
        
        return f'invisible="{condition}"'
    
    # Thay thế tất cả các attrs
    new_content = re.sub(pattern, replace_condition, content)
    
    return new_content

def process_file(file_path):
    """Xử lý một file XML"""
    print(f"Processing: {file_path}")
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    new_content = convert_attrs_to_invisible(content)
    
    if new_content != content:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"  ✓ Updated: {file_path}")
    else:
        print(f"  - No changes: {file_path}")

def main():
    """Main function"""
    base_path = "features/market/views/"
    xml_files = glob.glob(f"{base_path}*.xml")
    
    for file_path in xml_files:
        if os.path.exists(file_path):
            process_file(file_path)
    
    print("\n✅ Hoàn thành chuyển đổi attrs sang invisible!")

if __name__ == "__main__":
    main()
