import pytest
from utils.api_client import APIClient
from utils.assertions import APIAssertions
from typing import Optional, Dict
from config.test_config import TEST_DATA

class BaseTest:
    def setup_method(self):
        """Setup test fixtures for each test"""
        self.api_client = APIClient()
        self.assertions = APIAssertions()
        # Initialize last request/response
        self.last_response = None
        self.last_request_body = None

    def get_auth_token(self):
        """Get auth token for test"""
        login_data = {
            'username': TEST_DATA['users']['valid_user']['username'],
            'password': TEST_DATA['users']['valid_user']['password']
        }
        
        # Temporarily remove any existing token for login
        previous_token = self.api_client.auth_token
        self.api_client.set_auth_token(None)
        
        response = self.api_client.post('patient_login', json_data=login_data)
        
        # Restore previous token if login fails
        if response.status_code != 200:
            self.api_client.set_auth_token(previous_token)
            return
        
        response_data = response.json()
        self.api_client.set_auth_token(response_data['accessToken'])

    def make_request(self, endpoint: str, json_data: Optional[Dict] = None) -> Dict:
        """Make a request to an endpoint"""
        endpoint_config = TEST_DATA['endpoints'].get(endpoint)
        if not endpoint_config:
            raise ValueError(f"Unknown endpoint: {endpoint}")
        
        # Store the request body
        self.last_request_body = json_data
        
        # Make the request and store the response
        self.last_response = self.api_client.post(endpoint, json_data=json_data)
        return self.last_response 