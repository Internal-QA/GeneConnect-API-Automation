import pytest
import json
from utils.assertions import APIAssertions
from tests.base_test import BaseTest

class TestPatientLogin(BaseTest):
    @pytest.mark.smoke
    def test_patient_login_success(self):
        """Test successful patient login"""
        login_data = {
            "username": "pragya",
            "password": "pragya123"
        }
        
        response = self.make_request('patient_login', json_data=login_data)
        response_data = response.json()
        
        # Assert success response
        self.assertions.assert_status_code(response, 200)
        self.assertions.assert_response_contains_keys(response_data, [
            'success',
            'accessToken',
            'hasExistingChat',
            'userName',
            'message',
            'user_id'
        ])
        self.assertions.assert_response_values(response_data, {
            'success': True,
            'userName': login_data['username']
        })
        assert isinstance(response_data.get('hasExistingChat'), bool), "hasExistingChat should be a boolean value"
        
        # Verify token format
        assert isinstance(response_data.get('accessToken'), str) and len(response_data.get('accessToken')) > 0, "Access token should be non-empty string"

    @pytest.mark.regression
    def test_patient_login_wrong_username(self):
        """Test login with non-existent username"""
        login_data = {
            "username": "nonexistentuser",
            "password": "pragya123"
        }
        
        response = self.make_request('patient_login', json_data=login_data)
        response_data = response.json()
        
        # Assert error response
        self.assertions.assert_status_code(response, 500)
        self.assertions.assert_response_contains_keys(response_data, ['success', 'message'])
        self.assertions.assert_response_values(response_data, {
            'success': False,
            'message': 'Patient matching query does not exist.'
        })

    @pytest.mark.regression
    def test_patient_login_wrong_password(self):
        """Test login with wrong password"""
        login_data = {
            "username": "pragya",
            "password": "wrongpassword"
        }
        
        response = self.make_request('patient_login', json_data=login_data)
        response_data = response.json()
        
        # Assert error response
        self.assertions.assert_status_code(response, 401)
        self.assertions.assert_response_contains_keys(response_data, [
            'success',
            'accessToken',
            'hasExistingChat',
            'message'
        ])
        self.assertions.assert_response_values(response_data, {
            'success': False,
            'accessToken': '',
            'hasExistingChat': False,
            'message': 'Invalid login credentials'
        })

    @pytest.mark.regression
    def test_patient_login_missing_fields(self):
        """Test login with missing required fields"""
        test_cases = [
            {
                'field': 'username',
                'data': {'password': 'pragya123'},
                'expected_status': 500,
                'expected_response': {
                    'success': False,
                    'message': 'Patient matching query does not exist.'
                }
            },
            {
                'field': 'password',
                'data': {'username': 'pragya'},
                'expected_status': 401,
                'expected_response': {
                    'success': False,
                    'accessToken': '',
                    'hasExistingChat': False,
                    'message': 'Invalid login credentials'
                }
            }
        ]
        
        for test_case in test_cases:
            response = self.make_request('patient_login', json_data=test_case['data'])
            response_data = response.json()
            
            # Assert error response
            self.assertions.assert_status_code(response, test_case['expected_status'])
            self.assertions.assert_response_contains_keys(response_data, test_case['expected_response'].keys())
            self.assertions.assert_response_values(response_data, test_case['expected_response']) 