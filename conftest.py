import pytest
import json
import os
from datetime import datetime
from utils.api_client import APIClient
import shutil
from config.test_config import ALLURE_CONFIG
from utils.allure_utils import attach_logs_to_allure, attach_api_response

def pytest_addoption(parser):
    parser.addoption(
        "--env",
        action="store",
        default="dev",
        help="Environment to run tests against (dev/prod)"
    )

@pytest.fixture(scope="session")
def environment(request):
    return request.config.getoption("--env")

@pytest.fixture(scope="session")
def api_client():
    return APIClient()

@pytest.fixture(scope="function")
def test_data():
    """Load test data from JSON file"""
    data_file = os.path.join(os.path.dirname(__file__), "data", "payloads.json")
    with open(data_file, 'r') as f:
        return json.load(f)

def pytest_configure(config):
    """Create markers for test organization"""
    config.addinivalue_line("markers", "smoke: mark test as smoke test")
    config.addinivalue_line("markers", "regression: mark test as regression test")
    # Clean up old allure results
    allure_results_dir = ALLURE_CONFIG['results_dir']
    if os.path.exists(allure_results_dir):
        shutil.rmtree(allure_results_dir)
    os.makedirs(allure_results_dir, exist_ok=True)

@pytest.fixture(scope="session", autouse=True)
def setup_test_session():
    """Setup before test session starts"""
    print("\nTest session started")
    yield
    print("\nTest session finished")

@pytest.fixture(autouse=True)
def setup_test_case(request):
    """Setup before each test case"""
    test_name = request.node.name
    print(f"\nStarting test: {test_name}")
    start_time = datetime.now()
    
    yield
    
    duration = datetime.now() - start_time
    print(f"\nTest duration: {duration.total_seconds():.2f} seconds")

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Hook to handle test failure and attach logs/responses to Allure"""
    outcome = yield
    report = outcome.get_result()
    
    # Only handle test failures in call phase (test execution)
    if report.when == "call" and report.failed:
        # Get the test instance
        test_instance = item.instance
        
        # Attach logs to Allure report
        attach_logs_to_allure()
        
        # If the test has last_response attribute, attach it to Allure
        if hasattr(test_instance, 'last_response'):
            attach_api_response(
                test_instance.last_response,
                getattr(test_instance, 'last_request_body', None)
            ) 