# GeneConnect API Automation Framework

## Overview
This framework provides automated testing for the GeneConnect API endpoints, including patient signup, login, conversation management, and tree generation features.

## Framework Structure
```
GeneConnect-API-Automation/
├── config/
│   ├── test_config.py       # Test configuration settings
├── data/
│   ├── payloads.json       # API request/response schemas
├── tests/
│   ├── test_conversation.py
│   ├── test_generate_tree.py
│   ├── test_patient_login.py
│   └── test_patient_signup.py
├── utils/
│   ├── api_client.py       # API client with request handling
│   ├── assertions.py       # Custom test assertions
│   ├── allure_logger.py    # Allure reporting configuration
│   └── logger_config.py    # Logging configuration
├── logs/                   # Test execution logs
├── allure-results/         # Allure test reports
├── requirements.txt        # Project dependencies
└── pytest.ini             # Pytest configuration
```

## Features
- **API Testing**: Comprehensive test coverage for all GeneConnect API endpoints
- **Dynamic Test Data**: Automatic generation of unique test data for each test run
- **Detailed Reporting**: 
  - Allure reports with API request/response details
  - Detailed failure analysis
  - Test execution logs
- **Schema Validation**: JSON schema validation for API requests and responses
- **Jenkins Integration**: Ready for CI/CD pipeline integration

## Prerequisites
- Python 3.8 or higher
- pip (Python package installer)
- Allure command-line tools

## Installation
1. Clone the repository:
```bash
git clone <repository-url>
cd GeneConnect-API-Automation
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Install Allure command-line tools:
```bash
# For MacOS
brew install allure

# For Linux
sudo apt-add-repository ppa:qameta/allure
sudo apt-get update
sudo apt-get install allure
```

## Configuration
The framework can be configured through `config/test_config.py`:
- API base URL and endpoints
- Request timeout and retry settings
- Authentication tokens
- Logging settings
- Allure report configuration

## Running Tests
1. Run all tests:
```bash
pytest
```

2. Run specific test category:
```bash
pytest -m smoke  # Run smoke tests
pytest -m regression  # Run regression tests
```

3. Generate and view Allure report:
```bash
allure serve ./allure-results
```

## Test Reports
### Allure Reports
The framework generates detailed Allure reports including:
- Test execution summary
- API request/response details for each test
- Detailed logs for failed tests
- Test execution timeline
- Categorized test results

### Log Files
- Detailed logs are stored in the `logs` directory
- Each test run creates a timestamped log file
- Logs include:
  * API request/response details
  * Test execution steps
  * Error messages and stack traces
  * Assertion details

## Jenkins Integration
The framework is configured for Jenkins CI/CD pipeline:
1. Install Jenkins plugins:
   - Allure Jenkins Plugin
   - Python Plugin

2. Configure Jenkins job:
   ```groovy
   pipeline {
       agent any
       stages {
           stage('Test') {
               steps {
                   sh 'pip install -r requirements.txt'
                   sh 'pytest --alluredir=./allure-results'
               }
           }
           stage('Report') {
               steps {
                   allure([
                       includeProperties: false,
                       jdk: '',
                       properties: [],
                       reportBuildPolicy: 'ALWAYS',
                       results: [[path: 'allure-results']]
                   ])
               }
           }
       }
   }
   ```

## Test Coverage
1. Patient Signup API
   - Successful signup
   - Duplicate email/username/phone validation
   - Required field validation

2. Patient Login API
   - Successful login
   - Invalid credentials
   - Missing fields validation

3. Generate Tree API
   - Successful tree generation
   - Authorization validation

4. Conversation API
   - Form action validation for different relationships
   - Choice value validation
   - Authorization validation

## Contributing
1. Create a new branch for your feature
2. Add tests following existing patterns
3. Update documentation as needed
4. Submit a pull request

## Support
For any questions or issues, please contact the team at [contact@email.com]