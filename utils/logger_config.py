import logging
import os
from datetime import datetime

def cleanup_old_logs(logs_dir, keep_latest=10):
    """Clean up old log files and keep only the latest ones"""
    try:
        # Get all log files
        log_files = [f for f in os.listdir(logs_dir) if f.startswith('test_execution_')]
        
        # If we have more files than we want to keep
        if len(log_files) > keep_latest:
            # Sort files by creation time (oldest first)
            log_files.sort(key=lambda x: os.path.getctime(os.path.join(logs_dir, x)))
            
            # Remove the oldest files
            for f in log_files[:-keep_latest]:
                try:
                    os.remove(os.path.join(logs_dir, f))
                except Exception as e:
                    print(f"Failed to remove log file {f}: {str(e)}")
    except Exception as e:
        print(f"Error during log cleanup: {str(e)}")

def setup_logging():
    """Configure logging to both file and console with timestamp"""
    # Create logs directory if it doesn't exist
    if not os.path.exists('logs'):
        os.makedirs('logs')

    # Clean up old log files
    cleanup_old_logs('logs')

    # Create a timestamp for the log file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = f"logs/test_execution_{timestamp}.log"

    # Create formatter
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

    # Setup file handler
    file_handler = logging.FileHandler(log_file)
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.INFO)

    # Setup console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.INFO)

    # Get the root logger
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    # Remove any existing handlers
    logger.handlers = []

    # Add the handlers
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger

# Create and configure logger
logger = setup_logging() 