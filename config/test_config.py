"""Test configuration settings"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Environment Configuration
ENV = {
    'environment': os.getenv('ENVIRONMENT', 'dev'),
    'debug_mode': os.getenv('DEBUG_MODE', 'False').lower() == 'true'
}

# API Configuration
API_CONFIG = {
    'environment': ENV['environment'],
    'base_urls': {
        'dev': 'https://geneconnectpatient.shorthills.ai',
        'prod': 'https://geneconnectpatient.shorthills.ai'
    },
    'timeout': 60,
    'retry_attempts': 3,
    'headers': {
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    }
}

# Test Data Configuration
TEST_DATA = {
    'users': {
        'valid_user': {
            'username': 'pragya',
            'password': 'pragya123'
        }
    },
    'endpoints': {
        'patient_signup': 'server/patient_signup',
        'patient_login': 'server/verify_key',
        'conversation': 'server/conversation',
        'generate_tree': 'server/generate_tree'
    }
}

# Logging Configuration
LOG_CONFIG = {
    'log_level': 'INFO',
    'log_format': '%(asctime)s - %(levelname)s - %(message)s',
    'log_dir': 'logs',
    'max_log_files': 10  # Maximum number of log files to keep
}

# Allure Report Configuration
ALLURE_CONFIG = {
    'results_dir': 'allure-results',
    'report_dir': 'allure-report',
    'clear_old_results': True,  # Whether to clear old results before test run
    'categories': [
        {
            'name': 'API Errors',
            'pattern': '.*RequestException.*'
        },
        {
            'name': 'Validation Errors',
            'pattern': '.*AssertionError.*'
        }
    ]
} 