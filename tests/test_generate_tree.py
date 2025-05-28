import pytest
from tests.base_test import BaseTest
from utils.api_client import APIClient
from utils.assertions import APIAssertions
import json
import time

class TestGenerateTree(BaseTest):
    def setup_method(self):
        """Setup test fixtures for each test"""
        super().setup_method()

    @pytest.mark.smoke
    def test_generate_tree_success(self):
        """Test successful tree generation after conversation"""
        # First signup a new user
        timestamp = str(int(time.time()))
        signup_payload = {
            "dob": "1990-01-01",
            "email_id": f"test.user{timestamp}@yopmail.com",
            "password": "Test123456",
            "phone": f"98765{timestamp[-5:]}",
            "username": f"testuser{timestamp[-6:]}"
        }
        signup_response = self.make_request('patient_signup', json_data=signup_payload)
        self.assertions.assert_status_code(signup_response, 200)
        
        # Now login to get user_id and token
        login_payload = {
            "username": signup_payload["username"],
            "password": signup_payload["password"]
        }
        login_response = self.make_request('patient_login', json_data=login_payload)
        self.assertions.assert_status_code(login_response, 200)
        login_data = login_response.json()
        
        # Extract user_id and set auth token
        user_id = login_data['user_id']
        self.api_client.set_auth_token(login_data['accessToken'])
        
        # Call conversation API to set up data
        conversation_payload = {
            "user_id": user_id,
            "form_data": json.dumps({
                "firstName": "Proband",
                "lastName": "",
                "dob": None,
                "age": "26",
                "isAlive": True,
                "dateOfDeath": None,
                "gender": "female",
                "isAdopted": None,
                "additionalInfo": None,
                "isFormSubmitted": True,
                "conversation_tone": "indirect",
                "language": "en",
                "patient_name": "\"Proband\""
            }),
            "form_action": "update",
            "node_relationship": "P",
            "choice": "NA",
            "conversation_tone": "indirect",
            "language": "en",
            "patient_name": "\"Proband\""
        }
        
        # Call conversation API
        conversation_response = self.make_request('conversation', json_data=conversation_payload)
        self.assertions.assert_status_code(conversation_response, 200)
        
        # Now call generate_tree API
        response = self.make_request('generate_tree', json_data={})
        response_data = response.json()
        
        # Assert success response
        self.assertions.assert_status_code(response, 200)
        self.assertions.assert_response_contains_keys(response_data, [
            'success',
            'json_data'
        ])
        self.assertions.assert_response_values(response_data, {
            'success': True
        })
        
        # Verify json_data is not null
        assert response_data['json_data'] is not None, "json_data should not be null"

    @pytest.mark.regression
    def test_generate_tree_missing_auth_token_401(self):
        """Test tree generation fails with 401 when authorization token is not provided in headers"""
        
        self.api_client.set_auth_token(None)
        
        response = self.make_request('generate_tree', json_data={})
        response_data = response.json()
        
        # Assert error response
        self.assertions.assert_status_code(response, 401)
        self.assertions.assert_response_contains_keys(response_data, ['error'])
        self.assertions.assert_response_values(response_data, {
            'error': 'Token required'
        }) 