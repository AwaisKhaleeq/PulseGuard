import time
import logging
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.logging import log_api_request, log_api_response, get_logger

logger = get_logger(__name__)

class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for logging API requests and responses"""
    
    async def dispatch(self, request: Request, call_next):
        # Log request
        start_time = time.time()
        
        # Extract user info if available
        user_email = None
        if hasattr(request.state, 'user') and request.state.user:
            user_email = getattr(request.state.user, 'email', None)
        
        log_api_request(
            logger=logger,
            method=request.method,
            path=str(request.url.path),
            user=user_email,
            query_params=dict(request.query_params) if request.query_params else None,
            client_ip=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent")
        )
        
        # Process request
        response = await call_next(request)
        
        # Log response
        duration_ms = (time.time() - start_time) * 1000
        
        log_api_response(
            logger=logger,
            method=request.method,
            path=str(request.url.path),
            status_code=response.status_code,
            duration_ms=round(duration_ms, 2),
            user=user_email
        )
        
        return response

