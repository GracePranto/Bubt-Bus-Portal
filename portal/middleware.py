"""
============================================
FILE: portal/middleware.py
PURPOSE: Custom middleware for request logging and error handling
AUTHOR: Afroza Hoque Rimu (ID: 20234103239) - QA & System Integrator
============================================
"""
import logging
import time

# Configure logger for request tracking
logger = logging.getLogger(__name__)


# ============================================
# REQUEST LOGGER MIDDLEWARE
# Tracks every request for QA and debugging purposes
# AUTHOR: Afroza Hoque Rimu
# ============================================
class RequestLoggerMiddleware:
    """
    Logs every incoming request with method, path, status code,
    and response time. Helps QA identify slow endpoints and errors.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Record start time
        start_time = time.time()
        
        # Process the request
        response = self.get_response(request)
        
        # Calculate duration
        duration = round((time.time() - start_time) * 1000, 2)  # in ms
        
        # Log request details
        log_message = (
            f"[QA-LOG] {request.method} {request.path} "
            f"-> {response.status_code} ({duration}ms)"
        )
        print(log_message)  # Visible in runserver console
        
        return response
    
    def process_exception(self, request, exception):
        """Log any unhandled exceptions for QA review."""
        logger.error(
            f"[QA-ERROR] Exception in {request.path}: {str(exception)}"
        )
        return None
