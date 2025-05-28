import pytest
import allure
import json
import logging
from utils.logger_config import logger

def pytest_runtest_setup(item):
    """Add detailed logging before each test"""
    logger.info(f"\n{'='*80}")
    logger.info(f"Starting test: {item.nodeid}")
    allure.attach(f"Starting test: {item.nodeid}", "Test Start", allure.attachment_type.TEXT)

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when == "call":
        # Get test function object
        test_func = item.obj
        
        # Log API request/response for all tests
        if hasattr(test_func, 'last_request'):
            request_data = test_func.last_request
            allure.attach(
                json.dumps(request_data, indent=2),
                "API Request",
                allure.attachment_type.JSON
            )
            logger.info(f"API Request: {json.dumps(request_data, indent=2)}")

        if hasattr(test_func, 'last_response'):
            response_data = test_func.last_response
            allure.attach(
                json.dumps(response_data, indent=2),
                "API Response",
                allure.attachment_type.JSON
            )
            logger.info(f"API Response: {json.dumps(response_data, indent=2)}")

        # Log test result
        if report.passed:
            logger.info(f"Test passed: {item.nodeid}")
            allure.attach(
                "Test completed successfully",
                "Test Result",
                allure.attachment_type.TEXT
            )
        elif report.failed:
            logger.error(f"Test failed: {item.nodeid}")
            
            # Add detailed failure information
            if hasattr(report, "wasxfail"):
                failure_info = f"Expected failure: {report.wasxfail}"
                logger.error(failure_info)
                allure.attach(
                    failure_info,
                    "Expected Failure",
                    allure.attachment_type.TEXT
                )
            
            if call.excinfo is not None:
                # Log exception details
                exception_msg = str(call.excinfo.value)
                traceback_msg = str(call.excinfo.traceback)
                
                logger.error(f"Exception: {exception_msg}")
                logger.error(f"Traceback: {traceback_msg}")
                
                # Add detailed error info to Allure
                allure.attach(
                    exception_msg,
                    "Exception Details",
                    allure.attachment_type.TEXT
                )
                allure.attach(
                    traceback_msg,
                    "Full Traceback",
                    allure.attachment_type.TEXT
                )

                # If test has assertion error details, add them
                if hasattr(test_func, 'assertion_details'):
                    allure.attach(
                        json.dumps(test_func.assertion_details, indent=2),
                        "Assertion Details",
                        allure.attachment_type.JSON
                    )
        elif report.skipped:
            logger.info(f"Test skipped: {item.nodeid}")
            if hasattr(report, "wasxfail"):
                logger.info(f"Skip reason: {report.wasxfail}")
                allure.attach(
                    f"Skip reason: {report.wasxfail}",
                    "Skip Details",
                    allure.attachment_type.TEXT
                )

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):
    """Capture request/response data during test execution"""
    yield
    
    # Try to get test function object
    test_func = item.obj
    if hasattr(test_func, 'request_data'):
        logger.info("Request data:")
        logger.info(json.dumps(test_func.request_data, indent=2))
        allure.attach(
            json.dumps(test_func.request_data, indent=2),
            "Request Data",
            allure.attachment_type.JSON
        )
    
    if hasattr(test_func, 'response_data'):
        logger.info("Response data:")
        logger.info(json.dumps(test_func.response_data, indent=2))
        allure.attach(
            json.dumps(test_func.response_data, indent=2),
            "Response Data",
            allure.attachment_type.JSON
        ) 