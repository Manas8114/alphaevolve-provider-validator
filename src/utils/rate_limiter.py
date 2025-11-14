"""
Rate limiter using token bucket algorithm for API call management.
"""

import asyncio
import time
from typing import Dict, Optional
from dataclasses import dataclass, field

from ..core.config import config
from ..utils.logger import get_logger


@dataclass
class TokenBucket:
    """Token bucket for rate limiting."""
    capacity: int
    tokens: float = field(default_factory=lambda: 0)
    last_refill: float = field(default_factory=time.time)
    refill_rate: float = 1.0  # tokens per second
    
    def refill(self):
        """Refill tokens based on elapsed time."""
        now = time.time()
        elapsed = now - self.last_refill
        self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)
        self.last_refill = now
    
    def consume(self, tokens: int = 1) -> bool:
        """
        Try to consume tokens from the bucket.
        
        Args:
            tokens: Number of tokens to consume
            
        Returns:
            True if tokens were consumed, False otherwise
        """
        self.refill()
        if self.tokens >= tokens:
            self.tokens -= tokens
            return True
        return False


class RateLimiter:
    """
    Rate limiter using token bucket algorithm.
    Supports multiple rate limits per service.
    """
    
    def __init__(self):
        self.buckets: Dict[str, TokenBucket] = {}
        self.logger = get_logger("rate_limiter")
        self._lock = asyncio.Lock()
    
    def add_rate_limit(self, service: str, requests_per_minute: int):
        """
        Add a rate limit for a service.
        
        Args:
            service: Service name
            requests_per_minute: Maximum requests per minute
        """
        capacity = requests_per_minute
        refill_rate = requests_per_minute / 60.0  # tokens per second
        
        self.buckets[service] = TokenBucket(
            capacity=capacity,
            refill_rate=refill_rate
        )
        
        self.logger.info(f"Added rate limit for {service}: {requests_per_minute} req/min")
    
    async def acquire(self, service: str, tokens: int = 1, timeout: Optional[float] = None) -> bool:
        """
        Acquire tokens for a service with optional timeout.
        
        Args:
            service: Service name
            tokens: Number of tokens to acquire
            timeout: Maximum time to wait (None for no timeout)
            
        Returns:
            True if tokens were acquired, False if timeout
        """
        async with self._lock:
            if service not in self.buckets:
                # Default rate limit if not configured
                self.add_rate_limit(service, config.max_requests_per_minute)
            
            bucket = self.buckets[service]
            start_time = time.time()
            
            while not bucket.consume(tokens):
                if timeout and (time.time() - start_time) > timeout:
                    self.logger.warning(f"Rate limit timeout for {service}")
                    return False
                
                # Wait a bit before trying again
                await asyncio.sleep(0.1)
            
            self.logger.debug(f"Acquired {tokens} tokens for {service}")
            return True
    
    async def wait_for_capacity(self, service: str, tokens: int = 1) -> float:
        """
        Wait until enough tokens are available.
        
        Args:
            service: Service name
            tokens: Number of tokens needed
            
        Returns:
            Time waited in seconds
        """
        start_time = time.time()
        
        while not await self.acquire(service, tokens, timeout=0.1):
            await asyncio.sleep(0.1)
        
        return time.time() - start_time
    
    def get_status(self, service: str) -> Dict[str, float]:
        """
        Get current status of a rate limit bucket.
        
        Args:
            service: Service name
            
        Returns:
            Status information
        """
        if service not in self.buckets:
            return {"error": "Service not configured"}
        
        bucket = self.buckets[service]
        bucket.refill()
        
        return {
            "tokens_available": bucket.tokens,
            "capacity": bucket.capacity,
            "utilization": (bucket.capacity - bucket.tokens) / bucket.capacity,
            "refill_rate": bucket.refill_rate
        }
    
    def reset(self, service: Optional[str] = None):
        """
        Reset rate limit buckets.
        
        Args:
            service: Specific service to reset (None for all)
        """
        if service:
            if service in self.buckets:
                self.buckets[service].tokens = self.buckets[service].capacity
                self.logger.info(f"Reset rate limit for {service}")
        else:
            for svc in self.buckets:
                self.buckets[svc].tokens = self.buckets[svc].capacity
            self.logger.info("Reset all rate limits")


# Global rate limiter instance
rate_limiter = RateLimiter()
