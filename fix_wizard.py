# -*- coding: utf-8 -*-
"""
🔧 CONTRACTOR REPRESENTATIVE WIZARD - QUICK FIX

Script để fix các vấn đề thường gặp với wizard.
"""

def verify_and_fix_wizard():
    """Verify wizard configuration and apply fixes"""
    
    print("🔧 CONTRACTOR REPRESENTATIVE WIZARD - QUICK FIX")
    print("=" * 60)
    
    fixes_applied = []
    
    # 1. Check model file
    try:
        model_file = 'features/setting/wizards/contractor_representative_wizard.py'
        with open(model_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check for typos and fix them
        original_content = content
        
        # Fix common typos
        typo_fixes = [
            ('integration_serter_url', 'integration_server_url'),
            ('integration_sever_url', 'integration_server_url'),
            ('integation_server_url', 'integration_server_url'),
            ('intergration_server_url', 'integration_server_url'),
        ]
        
        for typo, correct in typo_fixes:
            if typo in content:
                content = content.replace(typo, correct)
                fixes_applied.append(f"Fixed typo: {typo} → {correct}")
        
        # Write back if changes were made
        if content != original_content:
            with open(model_file, 'w', encoding='utf-8') as f:
                f.write(content)
            print("✅ Model file updated with fixes")
        else:
            print("✅ Model file is correct")
            
    except Exception as e:
        print(f"❌ Error checking model file: {e}")
    
    # 2. Check view file
    try:
        view_file = 'features/setting/views/contractor_representative_wizard_views.xml'
        with open(view_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Fix XML typos
        for typo, correct in typo_fixes:
            if typo in content:
                content = content.replace(typo, correct)
                fixes_applied.append(f"Fixed XML typo: {typo} → {correct}")
        
        if content != original_content:
            with open(view_file, 'w', encoding='utf-8') as f:
                f.write(content)
            print("✅ View file updated with fixes")
        else:
            print("✅ View file is correct")
            
    except Exception as e:
        print(f"❌ Error checking view file: {e}")
    
    # 3. Verify field definitions
    try:
        import re
        with open(model_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check all field definitions
        field_pattern = r'(\w+)\s*=\s*fields\.(\w+)'
        fields = re.findall(field_pattern, content)
        
        expected_fields = [
            'name', 'description', 'contractor_type', 'email', 'phone',
            'address', 'website', 'status', 'external_id', 'registration_date',
            'integration_server_url'
        ]
        
        found_fields = [field[0] for field in fields]
        
        missing_fields = set(expected_fields) - set(found_fields)
        extra_fields = set(found_fields) - set(expected_fields)
        
        if missing_fields:
            print(f"⚠️  Missing fields: {missing_fields}")
        
        if extra_fields:
            print(f"ℹ️  Extra fields: {extra_fields}")
        
        if not missing_fields and not extra_fields:
            print("✅ All expected fields are present")
        
    except Exception as e:
        print(f"❌ Error verifying fields: {e}")
    
    # 4. Summary
    print("\n" + "=" * 60)
    if fixes_applied:
        print("🔧 FIXES APPLIED:")
        for fix in fixes_applied:
            print(f"  - {fix}")
        print("\n💡 Recommendation: Restart Odoo server to apply changes")
    else:
        print("✅ No fixes needed - wizard looks good!")
    
    print("\n🚀 Next steps:")
    print("1. Restart Odoo server if fixes were applied")
    print("2. Update the module: -u vnfield")
    print("3. Test the wizard functionality")

if __name__ == '__main__':
    verify_and_fix_wizard()