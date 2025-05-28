from typing import Dict, Any, List
from assertpy import assert_that
from jsonschema import validate as json_validate

class APIAssertions:
    @staticmethod
    def assert_status_code(response: Dict[str, Any], expected_code: int):
        """Assert the HTTP status code"""
        # Get status code from response object if available, otherwise from response dict
        status_code = response.status_code if hasattr(response, 'status_code') else response.get('status_code')
        assert_that(status_code).is_equal_to(expected_code)

    @staticmethod
    def assert_response_schema(response: Dict[str, Any], schema: Dict):
        """Validate response against JSON schema"""
        json_validate(instance=response, schema=schema)

    @staticmethod
    def assert_response_contains_keys(response: Dict[str, Any], keys: List[str]):
        """Assert that response contains all expected keys"""
        for key in keys:
            assert_that(response).contains_key(key)

    @staticmethod
    def assert_response_values(response: Dict[str, Any], expected_values: Dict[str, Any]):
        """Assert specific values in the response"""
        for key, value in expected_values.items():
            assert_that(response.get(key)).is_equal_to(value)

    @staticmethod
    def assert_list_length(response_list: List, expected_length: int):
        """Assert the length of a list in response"""
        assert_that(response_list).is_length(expected_length)

    @staticmethod
    def assert_sorted_list(response_list: List, key: str, reverse: bool = False):
        """Assert that a list is sorted by a specific key"""
        sorted_list = sorted(response_list, key=lambda x: x[key], reverse=reverse)
        assert_that(response_list).is_equal_to(sorted_list)

    @staticmethod
    def assert_response_time(response_time: float, max_time: float):
        """Assert that response time is within acceptable range"""
        assert_that(response_time).is_less_than_or_equal_to(max_time)

    @staticmethod
    def assert_error_message(response: Dict[str, Any], expected_message: str):
        """Assert error message in response"""
        assert_that(response.get('message')).is_equal_to(expected_message) 