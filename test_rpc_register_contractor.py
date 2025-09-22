# -*- coding: utf-8 -*-
"""
🧪 TEST SCRIPT: RPC Register Contractor Endpoint

Test the new rpc_register_contractor endpoint with various scenarios.
This script can be used to verify the endpoint works correctly.
"""

import unittest
from odoo.tests.common import TransactionCase
from odoo.exceptions import ValidationError


class TestRPCRegisterContractor(TransactionCase):
    """
    🧪 Test Cases for rpc_register_contractor endpoint
    """

    def setUp(self):
        super().setUp()
        self.contractor_model = self.env['vnfield.contractor']

    def test_successful_registration(self):
        """✅ Test successful contractor registration"""
        contractor_data = {
            'name': 'Test Contractor Co.',
            'description': 'Test contractor company for testing',
            'contractor_type': 'external',
            'external_id': 'TEST_001'
        }
        
        result = self.contractor_model.rpc_register_contractor(contractor_data)
        
        # Verify success
        self.assertTrue(result['success'])
        self.assertIsNotNone(result['contractor_id'])
        self.assertIn('Test Contractor Co.', result['message'])
        
        # Verify data structure
        self.assertIn('data', result)
        data = result['data']
        self.assertEqual(data['name'], 'Test Contractor Co.')
        self.assertEqual(data['contractor_type'], 'external')
        self.assertEqual(data['external_id'], 'TEST_001')

    def test_missing_required_fields(self):
        """❌ Test registration with missing required fields"""
        contractor_data = {
            'description': 'Missing name and contractor_type'
        }
        
        result = self.contractor_model.rpc_register_contractor(contractor_data)
        
        # Verify failure
        self.assertFalse(result['success'])
        self.assertIn('Missing required fields', result['message'])
        self.assertIsNone(result['contractor_id'])

    def test_invalid_contractor_type(self):
        """❌ Test registration with invalid contractor_type"""
        contractor_data = {
            'name': 'Invalid Type Contractor',
            'contractor_type': 'invalid_type'
        }
        
        result = self.contractor_model.rpc_register_contractor(contractor_data)
        
        # Verify failure
        self.assertFalse(result['success'])
        self.assertIn('Invalid contractor_type', result['message'])
        self.assertIsNone(result['contractor_id'])

    def test_duplicate_external_id(self):
        """❌ Test registration with duplicate external_id"""
        # Create first contractor
        contractor_data_1 = {
            'name': 'First Contractor',
            'contractor_type': 'external',
            'external_id': 'DUPLICATE_001'
        }
        result_1 = self.contractor_model.rpc_register_contractor(contractor_data_1)
        self.assertTrue(result_1['success'])
        
        # Try to create second contractor with same external_id
        contractor_data_2 = {
            'name': 'Second Contractor',
            'contractor_type': 'external',
            'external_id': 'DUPLICATE_001'
        }
        result_2 = self.contractor_model.rpc_register_contractor(contractor_data_2)
        
        # Verify failure
        self.assertFalse(result_2['success'])
        self.assertIn('already exists', result_2['message'])
        self.assertEqual(result_2['contractor_id'], result_1['contractor_id'])

    def test_duplicate_name(self):
        """❌ Test registration with duplicate name"""
        # Create first contractor
        contractor_data_1 = {
            'name': 'Duplicate Name Co.',
            'contractor_type': 'external'
        }
        result_1 = self.contractor_model.rpc_register_contractor(contractor_data_1)
        self.assertTrue(result_1['success'])
        
        # Try to create second contractor with same name
        contractor_data_2 = {
            'name': 'Duplicate Name Co.',
            'contractor_type': 'internal'
        }
        result_2 = self.contractor_model.rpc_register_contractor(contractor_data_2)
        
        # Verify failure
        self.assertFalse(result_2['success'])
        self.assertIn('already exists', result_2['message'])

    def test_response_data_structure(self):
        """✅ Test response data structure is complete"""
        contractor_data = {
            'name': 'Data Structure Test Co.',
            'description': 'Testing response data structure',
            'contractor_type': 'shared',
            'external_id': 'DATA_TEST_001'
        }
        
        result = self.contractor_model.rpc_register_contractor(contractor_data)
        
        # Verify success
        self.assertTrue(result['success'])
        
        # Verify all expected fields in response
        required_response_fields = ['success', 'contractor_id', 'message', 'data']
        for field in required_response_fields:
            self.assertIn(field, result)
        
        # Verify data structure
        data = result['data']
        expected_data_fields = ['id', 'name', 'description', 'contractor_type', 'external_id', 
                               'director_id', 'director_name', 'create_date']
        for field in expected_data_fields:
            self.assertIn(field, data)

    def test_director_assignment(self):
        """✅ Test that director_id is automatically assigned to current user"""
        contractor_data = {
            'name': 'Director Test Co.',
            'contractor_type': 'internal'
        }
        
        result = self.contractor_model.rpc_register_contractor(contractor_data)
        
        # Verify success
        self.assertTrue(result['success'])
        
        # Verify director_id is assigned
        data = result['data']
        self.assertIsNotNone(data['director_id'])
        self.assertIsNotNone(data['director_name'])


def manual_test_script():
    """
    🔧 Manual test script for development testing
    
    Run this in Odoo shell to test the RPC endpoint manually:
    
    # In Odoo shell:
    contractor_model = env['vnfield.contractor']
    
    # Test data
    test_data = {
        'name': 'Manual Test Contractor',
        'description': 'Testing RPC endpoint manually',
        'contractor_type': 'external',
        'external_id': 'MANUAL_001'
    }
    
    # Call endpoint
    result = contractor_model.rpc_register_contractor(test_data)
    print("Result:", result)
    """
    pass


if __name__ == '__main__':
    print("🧪 RPC Register Contractor Test Script")
    print("Use this script with Odoo test framework or manually in Odoo shell")
    print("\nTo run tests:")
    print("python -m odoo.tests.loader test_rpc_register_contractor")
    print("\nTo run manual test:")
    print("Run manual_test_script() in Odoo shell")