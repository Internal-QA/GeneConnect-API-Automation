import requests
import json
import allure
from utils.logger_config import logger
from typing import Optional, Dict, Any
from config.test_config import API_CONFIG, TEST_DATA
import inspect

class APIClient:
    def __init__(self):
        self.base_url = API_CONFIG['base_urls'][API_CONFIG['environment']]
        self.headers = API_CONFIG['headers'].copy()
        self.timeout = API_CONFIG['timeout']
        self._auth_token = None
        
        # Set initial token from config if available
        if API_CONFIG.get('api_token'):
            self.set_auth_token(API_CONFIG['api_token'])

    @property
    def auth_token(self) -> Optional[str]:
        """Get the current auth token"""
        return self._auth_token

    def set_auth_token(self, token: str) -> None:
        """Set authorization token for authenticated requests"""
        self._auth_token = token
        if token:
            self.headers['Authorization'] = token
        else:
            self.headers.pop('Authorization', None)

    def request(self, endpoint: str, params: Optional[Dict] = None, json_data: Optional[Dict] = None) -> requests.Response:
        """Make a request to an endpoint"""
        endpoint_path = TEST_DATA['endpoints'].get(endpoint)
        if not endpoint_path:
            raise ValueError(f"Unknown endpoint: {endpoint}")
            
        # Remove any leading slashes from endpoint path and ensure base_url doesn't end with slash
        endpoint_path = endpoint_path.lstrip('/')
        base_url = self.base_url.rstrip('/')
        
        url = f"{base_url}/{endpoint_path}"
        
        # Log request details
        logger.info(f"Making request to: {url}")
        logger.info(f"Request Headers: {self.headers}")
        if json_data:
            logger.info(f"Request Body: {json_data}")

        try:
            response = requests.post(
                url,
                json=json_data,
                headers=self.headers,
                params=params,
                timeout=self.timeout
            )
            
            # Log response
            logger.info(f"Response Status Code: {response.status_code}")
            try:
                response_data = response.json()
                logger.info(f"Response Body: {response_data}")
            except:
                logger.info(f"Response Body: {response.text}")

            return response

        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {str(e)}")
            raise

    def _store_assertion_details(self, status_code: int, response_data: Dict) -> None:
        """Store assertion details for failed requests"""
        current_frame = inspect.currentframe()
        try:
            while current_frame:
                if 'self' in current_frame.f_locals:
                    test_instance = current_frame.f_locals['self']
                    if hasattr(test_instance, '__class__') and test_instance.__class__.__name__.startswith('Test'):
                        test_instance.assertion_details = {
                            'expected_status': 'Success',
                            'actual_status': status_code,
                            'error_message': response_data.get('message', '') if isinstance(response_data, dict) else str(response_data)
                        }
                        break
                current_frame = current_frame.f_back
        finally:
            del current_frame

    def _store_test_data(self, request_data: Dict, response_data: Dict) -> None:
        """Store request/response data for test reporting"""
        current_frame = inspect.currentframe()
        try:
            while current_frame:
                if 'self' in current_frame.f_locals:
                    test_instance = current_frame.f_locals['self']
                    if hasattr(test_instance, '__class__') and test_instance.__class__.__name__.startswith('Test'):
                        test_instance.last_request = request_data
                        test_instance.last_response = response_data
                        break
                current_frame = current_frame.f_back
        finally:
            del current_frame

    def get(self, endpoint: str, params: Optional[Dict] = None) -> requests.Response:
        """Send GET request"""
        return self.request(endpoint, params=params)

    def post(self, endpoint: str, json_data: Optional[Dict] = None) -> requests.Response:
        """Send POST request with JSON payload"""
        return self.request(endpoint, json_data=json_data)

    def put(self, endpoint: str, json_data: Optional[Dict] = None) -> Dict[str, Any]:
        """Send PUT request with JSON payload"""
        return self.request(endpoint, json_data=json_data)

    def delete(self, endpoint: str) -> Dict[str, Any]:
        """Send DELETE request"""
        return self.request(endpoint) 