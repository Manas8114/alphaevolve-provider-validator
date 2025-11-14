"""
Retry handler with exponential backoff for resilient API calls.
"""

import asyncio
import random
from typing import Any, Callable, Optional
from datetime import datetime, timedelta

from ..core.exceptions import ValidationError, APIError
from ..utils.logger import get_logger


class RetryHandler:
    """
    Handles retry logic with exponential backoff and jitter.
    """
    
    def __init__(self, max_retries: int = 3, base_delay: float = 1.0, 
                 max_delay: float = 60.0, jitter: bool = True):
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.jitter = jitter
        self.logger = get_logger("retry_handler")
    
    async def execute_with_retry(self, func: Callable, *args, **kwargs) -> Any:
        """
        Execute a function with retry logic.
        
        Args:
            func: Function to execute
            *args: Function arguments
            **kwargs: Function keyword arguments
            
        Returns:
            Function result
            
        Raises:
            ValidationError: If all retries fail
        """
        last_exception = None
        
        for attempt in range(self.max_retries + 1):
            try:
                if asyncio.iscoroutinefunction(func):
                    return await func(*args, **kwargs)
                else:
                    return func(*args, **kwargs)
                    
            except Exception as e:
                last_exception = e
                
                if attempt == self.max_retries:
                    self.logger.error(f"All {self.max_retries} retry attempts failed")
                    break
                
                delay = self._calculate_delay(attempt)
                self.logger.warning(
                    f"Attempt {attempt + 1} failed: {str(e)}. "
                    f"Retrying in {delay:.2f} seconds..."
                )
                
                await asyncio.sleep(delay)
        
        # If we get here, all retries failed
        if isinstance(last_exception, APIError):
            raise last_exception
        else:
            raise ValidationError(
                f"Function execution failed after {self.max_retries} retries",
                error_type="retry_exhausted",
                details={"last_error": str(last_exception)}
            )
    
    def _calculate_delay(self, attempt: int) -> float:
        """
        Calculate delay for retry attempt with exponential backoff and jitter.
        
        Args:
            attempt: Current attempt number (0-based)
            
        Returns:
            Delay in seconds
        """
        # Exponential backoff: delay = base_delay * (2 ^ attempt)
        delay = self.base_delay * (2 ** attempt)
        
        # Cap at max_delay
        delay = min(delay, self.max_delay)
        
        # Add jitter to prevent thundering herd
        if self.jitter:
            jitter_range = delay * 0.1  # 10% jitter
            jitter = random.uniform(-jitter_range, jitter_range)
            delay += jitter
        
        return max(0, delay)
    
    async def execute_with_circuit_breaker(self, func: Callable, 
                                          failure_threshold: int = 5,
                                          timeout: float = 60.0) -> Any:
        """
        Execute function with circuit breaker pattern.
        
        Args:
            func: Function to execute
            failure_threshold: Number of failures before opening circuit
            timeout: Time to wait before attempting to close circuit
            
        Returns:
            Function result
        """
        # This is a simplified circuit breaker implementation
        # In production, you'd want a more sophisticated implementation
        try:
            return await asyncio.wait_for(
                self.execute_with_retry(func),
                timeout=timeout
            )
        except asyncio.TimeoutError:
            raise ValidationError(
                "Function execution timed out",
                error_type="timeout"
            )
        except Exception as e:
            raise ValidationError(
                f"Circuit breaker opened due to failures: {str(e)}",
                error_type="circuit_breaker_open"
            )
