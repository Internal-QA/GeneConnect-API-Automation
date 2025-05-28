import allure
import json
import os
from datetime import datetime

def attach_logs_to_allure():
    """Attach the latest test execution log to Allure report"""
    logs_dir = os.path.join(os.getcwd(), 'logs')
    if not os.path.exists(logs_dir):
        return
    
    # Get the latest log file
    log_files = [f for f in os.listdir(logs_dir) if f.startswith('test_execution_')]
    if not log_files:
        return
    
    latest_log = max(log_files, key=lambda x: os.path.getctime(os.path.join(logs_dir, x)))
    log_path = os.path.join(logs_dir, latest_log)
    
    try:
        with open(log_path, 'r') as f:
            log_content = f.read()
            allure.attach(
                log_content,
                name="Test Execution Log",
                attachment_type=allure.attachment_type.TEXT
            )
    except Exception as e:
        print(f"Failed to attach log file: {str(e)}")

def attach_api_response(response, request_body=None):
    """Attach API request and response to Allure report"""
    try:
        # Attach request body if provided
        if request_body:
            allure.attach(
                json.dumps(request_body, indent=2),
                name="Request Body",
                attachment_type=allure.attachment_type.JSON
            )
        
        # Attach response body
        response_body = response.json() if hasattr(response, 'json') else response
        allure.attach(
            json.dumps(response_body, indent=2),
            name="Response Body",
            attachment_type=allure.attachment_type.JSON
        )
        
        # Attach response headers if available
        if hasattr(response, 'headers'):
            allure.attach(
                json.dumps(dict(response.headers), indent=2),
                name="Response Headers",
                attachment_type=allure.attachment_type.JSON
            )
    except Exception as e:
        print(f"Failed to attach API response: {str(e)}") 