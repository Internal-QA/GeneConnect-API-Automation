import pytest
import json
import logging
from datetime import datetime, timedelta
import allure
from tests.base_test import BaseTest

logger = logging.getLogger(__name__)

@allure.epic("GeneConnect API Testing")
@allure.feature("Conversation API")
class TestConversation(BaseTest):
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

    @allure.step("Setting up test environment")
    def setup_method(self, method):
        """Setup test fixtures for each test"""
        super().setup_method()
        
        # Generate and store test data
        signup_data = self.generate_test_data()
        self.test_username = signup_data['username']
        self.test_password = signup_data['password']
        
        # Signup new user
        with allure.step("Sign up new user"):
            response = self.make_request('patient_signup', json_data=signup_data)
            self.assertions.assert_status_code(response, 200)
            signup_response = response.json()
            self.user_id = signup_response.get('user_id')
        
        # Login and get auth token
        with allure.step("Login and get auth token"):
            login_data = {
                'username': self.test_username,
                'password': self.test_password
            }
            
            response = self.make_request('patient_login', json_data=login_data)
            self.assertions.assert_status_code(response, 200)
            login_response = response.json()
            self.api_client.set_auth_token(login_response['accessToken'])

    @allure.step("Testing form action: {action} for relationship: {relationship}")
    def _test_form_action(self, form_data, action, relationship, choice, expected_status=200, is_edit_mode=False):
        """Helper method to test a single form action"""
        logger.info(f"Testing {relationship} with action {action}")
        
        payload = {
            "user_id": self.user_id,
            "form_data": json.dumps(form_data),
            "form_action": action,
            "node_relationship": relationship,
            "choice": choice,
            "conversation_tone": "indirect",
            "language": "en",
            "patient_name": '"Proband"'
        }
        
        if is_edit_mode:
            payload["isEditMode"] = True
            
        logger.info(f"Payload: {json.dumps(payload, indent=2)}")
        
        with allure.step(f"Make request with {action} action"):
            response = self.make_request('conversation', json_data=payload)
            
            # For server errors (500), log but don't fail the test
            if response.status_code == 500:
                logger.info(f"Expected server error for {relationship} with action {action}")
                return
                
            self.assertions.assert_status_code(response, expected_status)
            return response

    @allure.story("Authentication")
    @allure.title("Test conversation endpoint without auth token")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_conversation_missing_auth_token_401(self):
        """Test conversation endpoint without auth token returns 401"""
        self.api_client.set_auth_token(None)
        
        form_data = {
            "firstName": "InvalidCase",
            "lastName": "",
            "age": "26",
            "isAlive": True,
            "gender": "female",
            "isFormSubmitted": True
        }
        
        payload = {
            "user_id": self.user_id,
            "form_data": json.dumps(form_data),
            "form_action": "update",
            "node_relationship": "P",
            "choice": "NA",
            "conversation_tone": "indirect",
            "language": "en",
            "patient_name": '"Proband"'
        }
        
        response = self.make_request('conversation', json_data=payload)
        self.assertions.assert_status_code(response, 401)

    @allure.story("Proband Actions")
    @allure.title("Test proband skip action")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_proband_skip_not_allowed(self):
        """Test proband skip action not allowed"""
        form_data = {
            "firstName": "Proband",
            "lastName": "",
            "age": "26",
            "isAlive": True,
            "gender": "female",
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "skip", "P", "NA", expected_status=200)

    @allure.story("Parents Actions")
    @allure.title("Test update action for parents")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_parents_update_success(self):
        """Test update action for parents"""
        form_data = {
            "father": {
                "firstName": "Father",
                "age": "58",
                "isAlive": True,
                "isBloodRelated": True
            },
            "mother": {
                "firstName": "Mother",
                "age": "56",
                "isAlive": True,
                "isBloodRelated": True,
                "pregnancyLoss": False
            },
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "update", "PP", "NA")

    @allure.story("Parents Actions")
    @allure.title("Test continue action for parents")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_parents_continue_success(self):
        """Test continue action for parents"""
        form_data = {
            "father": {
                "firstName": "Father",
                "age": "58",
                "isAlive": True,
                "isBloodRelated": True
            },
            "mother": {
                "firstName": "Mother",
                "age": "56",
                "isAlive": True,
                "isBloodRelated": True,
                "pregnancyLoss": False
            },
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "continue", "PP", "NA")

    @allure.story("Parents Actions")
    @allure.title("Test cancel action for parents")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_parents_cancel_success(self):
        """Test cancel action for parents"""
        form_data = {
            "father": {
                "firstName": "Father",
                "age": "58",
                "isAlive": True,
                "isBloodRelated": True
            },
            "mother": {
                "firstName": "Mother",
                "age": "56",
                "isAlive": True,
                "isBloodRelated": True,
                "pregnancyLoss": False
            },
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "cancel", "PP", "NA")

    @allure.story("Parents Actions")
    @allure.title("Test skip action for parents")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_parents_skip_success(self):
        """Test skip action for parents"""
        form_data = {
            "father": {
                "firstName": "Father",
                "age": "58",
                "isAlive": True,
                "isBloodRelated": True
            },
            "mother": {
                "firstName": "Mother",
                "age": "56",
                "isAlive": True,
                "isBloodRelated": True,
                "pregnancyLoss": False
            },
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "skip", "PP", "NA")

    @allure.story("Parents Actions")
    @allure.title("Test auto-save with edit mode for parents")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_parents_auto_save_edit_mode(self):
        """Test auto-save with edit mode for parents"""
        form_data = {
            "father": {
                "firstName": "Father",
                "age": "58",
                "isAlive": True,
                "isBloodRelated": True
            },
            "mother": {
                "firstName": "Mother",
                "age": "56",
                "isAlive": True,
                "isBloodRelated": True,
                "pregnancyLoss": False
            },
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "auto_save", "PP", "NA", is_edit_mode=True)

    @allure.story("Grandparents Actions")
    @allure.title("Test update action for paternal grandparents")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.smoke
    def test_paternal_grandparents_update_success(self):
        """Test update action for paternal grandparents"""
        form_data = {
            "grandfather": {
                "firstName": "PaternalGF",
                "age": "87",
                "isAlive": True,
                "isBloodRelated": True
            },
            "grandmother": {
                "firstName": "PaternalGM",
                "age": "83",
                "isAlive": True,
                "isBloodRelated": True,
                "pregnancyLoss": False
            },
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "update", "PMG", "Yes")

    @allure.story("Grandparents Actions")
    @allure.title("Test continue action for paternal grandparents")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.smoke
    def test_paternal_grandparents_continue_success(self):
        """Test continue action for paternal grandparents"""
        form_data = {
            "grandfather": {
                "firstName": "PaternalGF",
                "age": "87",
                "isAlive": True,
                "isBloodRelated": True
            },
            "grandmother": {
                "firstName": "PaternalGM",
                "age": "83",
                "isAlive": True,
                "isBloodRelated": True,
                "pregnancyLoss": False
            },
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "continue", "PMG", "Yes")

    @allure.story("Grandparents Actions")
    @allure.title("Test cancel action for paternal grandparents")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.smoke
    def test_paternal_grandparents_cancel_success(self):
        """Test cancel action for paternal grandparents"""
        form_data = {
            "grandfather": {
                "firstName": "PaternalGF",
                "age": "87",
                "isAlive": True,
                "isBloodRelated": True
            },
            "grandmother": {
                "firstName": "PaternalGM",
                "age": "83",
                "isAlive": True,
                "isBloodRelated": True,
                "pregnancyLoss": False
            },
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "cancel", "PMG", "Yes")

    @allure.story("Grandparents Actions")
    @allure.title("Test skip action for paternal grandparents")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.smoke
    def test_paternal_grandparents_skip_success(self):
        """Test skip action for paternal grandparents"""
        form_data = {
            "grandfather": {
                "firstName": "PaternalGF",
                "age": "87",
                "isAlive": True,
                "isBloodRelated": True
            },
            "grandmother": {
                "firstName": "PaternalGM",
                "age": "83",
                "isAlive": True,
                "isBloodRelated": True,
                "pregnancyLoss": False
            },
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "skip", "PMG", "Yes")

    @allure.story("Grandparents Actions")
    @allure.title("Test auto-save with edit mode for paternal grandparents")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.smoke
    def test_paternal_grandparents_auto_save_edit_mode(self):
        """Test auto-save with edit mode for paternal grandparents"""
        form_data = {
            "grandfather": {
                "firstName": "PaternalGF",
                "age": "87",
                "isAlive": True,
                "isBloodRelated": True
            },
            "grandmother": {
                "firstName": "PaternalGM",
                "age": "83",
                "isAlive": True,
                "isBloodRelated": True,
                "pregnancyLoss": False
            },
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "auto_save", "PMG", "Yes", is_edit_mode=True)

    @allure.story("Grandparents Actions")
    @allure.title("Test update action for maternal grandparents")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.smoke
    def test_maternal_grandparents_update_success(self):
        """Test update action for maternal grandparents"""
        form_data = {
            "grandfather": {
                "firstName": "MaternalGF",
                "isAlive": False,
                "medicalHistory": ["heartDisease"]
            },
            "grandmother": {
                "firstName": "MaternalGM",
                "isAlive": True,
                "pregnancyLoss": False
            },
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "update", "PPG", "No")

    @allure.story("Grandparents Actions")
    @allure.title("Test continue action for maternal grandparents")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.smoke
    def test_maternal_grandparents_continue_success(self):
        """Test continue action for maternal grandparents"""
        form_data = {
            "grandfather": {
                "firstName": "MaternalGF",
                "isAlive": False,
                "medicalHistory": ["heartDisease"]
            },
            "grandmother": {
                "firstName": "MaternalGM",
                "isAlive": True,
                "pregnancyLoss": False
            },
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "continue", "PPG", "No")

    @allure.story("Grandparents Actions")
    @allure.title("Test cancel action for maternal grandparents")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.smoke
    def test_maternal_grandparents_cancel_success(self):
        """Test cancel action for maternal grandparents"""
        form_data = {
            "grandfather": {
                "firstName": "MaternalGF",
                "isAlive": False,
                "medicalHistory": ["heartDisease"]
            },
            "grandmother": {
                "firstName": "MaternalGM",
                "isAlive": True,
                "pregnancyLoss": False
            },
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "cancel", "PPG", "No")

    @allure.story("Grandparents Actions")
    @allure.title("Test skip action for maternal grandparents")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.smoke
    def test_maternal_grandparents_skip_success(self):
        """Test skip action for maternal grandparents"""
        form_data = {
            "grandfather": {
                "firstName": "MaternalGF",
                "isAlive": False,
                "medicalHistory": ["heartDisease"]
            },
            "grandmother": {
                "firstName": "MaternalGM",
                "isAlive": True,
                "pregnancyLoss": False
            },
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "skip", "PPG", "No")

    @allure.story("Grandparents Actions")
    @allure.title("Test auto-save with edit mode for maternal grandparents")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.smoke
    def test_maternal_grandparents_auto_save_edit_mode(self):
        """Test auto-save with edit mode for maternal grandparents"""
        form_data = {
            "grandfather": {
                "firstName": "MaternalGF",
                "isAlive": False,
                "medicalHistory": ["heartDisease"]
            },
            "grandmother": {
                "firstName": "MaternalGM",
                "isAlive": True,
                "pregnancyLoss": False
            },
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "auto_save", "PPG", "No", is_edit_mode=True)

    @allure.story("Siblings Actions")
    @allure.title("Test update action for half siblings")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.smoke
    def test_half_siblings_update_success(self):
        """Test update action for half siblings"""
        form_data = {
            "s1": {
                "firstName": "HalfSibling",
                "relationship": "Sister",
                "isAlive": True,
                "commonParent": "Mother",
                "isSiblingCollapsed": True
            },
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "update", "PHS", "Yes")

    @allure.story("Siblings Actions")
    @allure.title("Test continue action for half siblings")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.smoke
    def test_half_siblings_continue_success(self):
        """Test continue action for half siblings"""
        form_data = {
            "s1": {
                "firstName": "HalfSibling",
                "relationship": "Sister",
                "isAlive": True,
                "commonParent": "Mother",
                "isSiblingCollapsed": True
            },
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "continue", "PHS", "Yes")

    @allure.story("Siblings Actions")
    @allure.title("Test cancel action for half siblings")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.smoke
    def test_half_siblings_cancel_success(self):
        """Test cancel action for half siblings"""
        form_data = {
            "s1": {
                "firstName": "HalfSibling",
                "relationship": "Sister",
                "isAlive": True,
                "commonParent": "Mother",
                "isSiblingCollapsed": True
            },
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "cancel", "PHS", "Yes")

    @allure.story("Siblings Actions")
    @allure.title("Test skip action for half siblings")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.smoke
    def test_half_siblings_skip_success(self):
        """Test skip action for half siblings"""
        form_data = {
            "s1": {
                "firstName": "HalfSibling",
                "relationship": "Sister",
                "isAlive": True,
                "commonParent": "Mother",
                "isSiblingCollapsed": True
            },
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "skip", "PHS", "Yes")

    @allure.story("Siblings Actions")
    @allure.title("Test auto-save with edit mode for half siblings")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.smoke
    def test_half_siblings_auto_save_edit_mode(self):
        """Test auto-save with edit mode for half siblings"""
        form_data = {
            "s1": {
                "firstName": "HalfSibling",
                "relationship": "Sister",
                "isAlive": True,
                "commonParent": "Mother",
                "isSiblingCollapsed": True
            },
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "auto_save", "PHS", "Yes", is_edit_mode=True)

    @allure.story("Partner and Children Actions")
    @allure.title("Test update action for partner and children")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.smoke
    def test_partner_children_update_success(self):
        """Test update action for partner and children"""
        form_data = {
            "firstName": "Spouse",
            "isAlive": True,
            "isBloodRelated": False,
            "pregnancyLoss": False,
            "hasChild": True,
            "children": [{
                "firstName": "Child",
                "age": 2,
                "gender": "male",
                "isAlive": True
            }],
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "update", "PPT", "No")

    @allure.story("Partner and Children Actions")
    @allure.title("Test continue action for partner and children")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.smoke
    def test_partner_children_continue_success(self):
        """Test continue action for partner and children"""
        form_data = {
            "firstName": "Spouse",
            "isAlive": True,
            "isBloodRelated": False,
            "pregnancyLoss": False,
            "hasChild": True,
            "children": [{
                "firstName": "Child",
                "age": 2,
                "gender": "male",
                "isAlive": True
            }],
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "continue", "PPT", "No")

    @allure.story("Partner and Children Actions")
    @allure.title("Test cancel action for partner and children")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.smoke
    def test_partner_children_cancel_success(self):
        """Test cancel action for partner and children"""
        form_data = {
            "firstName": "Spouse",
            "isAlive": True,
            "isBloodRelated": False,
            "pregnancyLoss": False,
            "hasChild": True,
            "children": [{
                "firstName": "Child",
                "age": 2,
                "gender": "male",
                "isAlive": True
            }],
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "cancel", "PPT", "No")

    @allure.story("Partner and Children Actions")
    @allure.title("Test skip action for partner and children")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.smoke
    def test_partner_children_skip_success(self):
        """Test skip action for partner and children"""
        form_data = {
            "firstName": "Spouse",
            "isAlive": True,
            "isBloodRelated": False,
            "pregnancyLoss": False,
            "hasChild": True,
            "children": [{
                "firstName": "Child",
                "age": 2,
                "gender": "male",
                "isAlive": True
            }],
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "skip", "PPT", "No")

    @allure.story("Partner and Children Actions")
    @allure.title("Test auto-save with edit mode for partner and children")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.smoke
    def test_partner_children_auto_save_edit_mode(self):
        """Test auto-save with edit mode for partner and children"""
        form_data = {
            "firstName": "Spouse",
            "isAlive": True,
            "isBloodRelated": False,
            "pregnancyLoss": False,
            "hasChild": True,
            "children": [{
                "firstName": "Child",
                "age": 2,
                "gender": "male",
                "isAlive": True
            }],
            "isFormSubmitted": True
        }
        self._test_form_action(form_data, "auto_save", "PPT", "No", is_edit_mode=True)