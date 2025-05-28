import pytest
import json
from utils.assertions import APIAssertions
from tests.base_test import BaseTest
from datetime import datetime, timedelta

class TestPatient(BaseTest):
    def generate_test_data(self):
        """Generate unique test data for patient signup"""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        # Calculate a date that's at least 1 year ago
        one_year_ago = datetime.now() - timedelta(days=365)
        dob = one_year_ago.strftime("%Y-%m-%d")
        
        return {
            "dob": dob,
            "email_id": f"test.user{timestamp}@yopmail.com",
            "password": "Test123456",
            "phone": f"98765{timestamp[-5:]}",
            "username": f"testuser{timestamp[-6:]}"
        }

    @pytest.mark.smoke
    def test_patient_signup_success(self):
        """Test successful patient signup"""
        # Generate unique test data
        signup_data = self.generate_test_data()
        
        # Make the signup request
        response = self.make_request('patient_signup', json_data=signup_data)
        response_data = response.json()
        
        # Assert success response
        self.assertions.assert_status_code(response, 200)
        self.assertions.assert_response_contains_keys(response_data, ['success', 'message', 'user_id', 'username'])
        self.assertions.assert_response_values(response_data, {
            'success': True,
            'message': 'Signup successful',
            'username': signup_data['username']
        })
        
        # Store user data for future tests if needed
        self.test_user_data = signup_data

    @pytest.mark.regression
    def test_patient_signup_missing_required_fields(self):
        """Test patient signup with missing required fields"""
        # Test each required field missing one at a time
        required_fields = ['dob', 'email_id', 'password', 'phone', 'username']
        
        for field in required_fields:
            signup_data = self.generate_test_data()
            del signup_data[field]
            
            response = self.make_request('patient_signup', json_data=signup_data)
            response_data = response.json()
            
            # Assert error response
            self.assertions.assert_status_code(response, 400)
            self.assertions.assert_response_contains_keys(response_data, ['success', 'message'])
            self.assertions.assert_response_values(response_data, {
                'success': False,
                'message': 'All input fields are required'
            })

    @pytest.mark.regression
    def test_patient_signup_duplicate_email(self):
        """Test patient signup with duplicate email"""
        # First signup
        signup_data = self.generate_test_data()
        response = self.make_request('patient_signup', json_data=signup_data)
        assert response.status_code == 200, "First signup should succeed"
        
        # Create new data with same email but different username and phone
        duplicate_data = self.generate_test_data()
        duplicate_data['email_id'] = signup_data['email_id']
        
        # Try to signup again with same email
        response = self.make_request('patient_signup', json_data=duplicate_data)
        response_data = response.json()
        
        # Assert error response
        self.assertions.assert_status_code(response, 500)
        self.assertions.assert_response_contains_keys(response_data, ['success', 'message'])
        self.assertions.assert_response_values(response_data, {
            'success': False,
            'message': f'Error storing user data: (1062, "Duplicate entry \'{signup_data["email_id"]}\' for key \'patients.user_email\'")'
        })

    @pytest.mark.regression
    def test_patient_signup_duplicate_username(self):
        """Test patient signup with duplicate username"""
        # First signup
        signup_data = self.generate_test_data()
        response = self.make_request('patient_signup', json_data=signup_data)
        assert response.status_code == 200, "First signup should succeed"
        
        # Create new data with same username but different email and phone
        duplicate_data = self.generate_test_data()
        duplicate_data['username'] = signup_data['username']
        
        # Try to signup again with same username
        response = self.make_request('patient_signup', json_data=duplicate_data)
        response_data = response.json()
        
        # Assert error response
        self.assertions.assert_status_code(response, 500)
        self.assertions.assert_response_contains_keys(response_data, ['success', 'message'])
        self.assertions.assert_response_values(response_data, {
            'success': False,
            'message': 'Error storing user data: Username is already in use.'
        })

    @pytest.mark.regression
    def test_patient_signup_duplicate_phone(self):
        """Test patient signup with duplicate phone"""
        # First signup
        signup_data = self.generate_test_data()
        response = self.make_request('patient_signup', json_data=signup_data)
        assert response.status_code == 200, "First signup should succeed"
        
        # Create new data with same phone but different email and username
        # Use current timestamp to ensure uniqueness
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S%f")
        duplicate_data = self.generate_test_data()
        duplicate_data.update({
            'phone': signup_data['phone'],  # Keep the same phone
            'email_id': f"test.user{timestamp}@yopmail.com",  # Ensure unique email
            'username': f"testuser{timestamp[-8:]}"  # Ensure unique username
        })
        
        # Try to signup again with same phone
        response = self.make_request('patient_signup', json_data=duplicate_data)
        response_data = response.json()
        
        # Assert error response
        self.assertions.assert_status_code(response, 500)
        self.assertions.assert_response_contains_keys(response_data, ['success', 'message'])
        self.assertions.assert_response_values(response_data, {
            'success': False,
            'message': f'Error storing user data: (1062, "Duplicate entry \'{signup_data["phone"]}\' for key \'patients.user_phone\'")'
        }) 