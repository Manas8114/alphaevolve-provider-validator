"""
Cache manager for API responses and validation results.
"""

import json
import pickle
import asyncio
from typing import Any, Optional, Dict, Union
from datetime import datetime, timedelta
import hashlib

from ..core.config import config
from ..utils.logger import get_logger


class CacheManager:
    """
    Cache manager with TTL support and multiple storage backends.
    """
    
    def __init__(self):
        self.logger = get_logger("cache_manager")
        self._memory_cache: Dict[str, Dict[str, Any]] = {}
        self._lock = asyncio.Lock()
    
    def _generate_key(self, prefix: str, *args, **kwargs) -> str:
        """
        Generate a cache key from arguments.
        
        Args:
            prefix: Key prefix
            *args: Positional arguments
            **kwargs: Keyword arguments
            
        Returns:
            Generated cache key
        """
        key_data = {
            "prefix": prefix,
            "args": args,
            "kwargs": kwargs
        }
        key_string = json.dumps(key_data, sort_keys=True)
        return f"{prefix}:{hashlib.md5(key_string.encode()).hexdigest()}"
    
    async def get(self, key: str) -> Optional[Any]:
        """
        Get a value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None
        """
        async with self._lock:
            if key not in self._memory_cache:
                return None
            
            entry = self._memory_cache[key]
            
            # Check if expired
            if datetime.utcnow() > entry['expires_at']:
                del self._memory_cache[key]
                self.logger.debug(f"Cache key {key} expired")
                return None
            
            self.logger.debug(f"Cache hit for key {key}")
            return entry['value']
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """
        Set a value in cache with TTL.
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Time to live in seconds (None for default)
            
        Returns:
            True if successful
        """
        if ttl is None:
            ttl = config.cache_ttl
        
        expires_at = datetime.utcnow() + timedelta(seconds=ttl)
        
        async with self._lock:
            self._memory_cache[key] = {
                'value': value,
                'expires_at': expires_at,
                'created_at': datetime.utcnow()
            }
            
            self.logger.debug(f"Cached value for key {key} with TTL {ttl}s")
            return True
    
    async def delete(self, key: str) -> bool:
        """
        Delete a value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            True if key existed and was deleted
        """
        async with self._lock:
            if key in self._memory_cache:
                del self._memory_cache[key]
                self.logger.debug(f"Deleted cache key {key}")
                return True
            return False
    
    async def clear(self, pattern: Optional[str] = None) -> int:
        """
        Clear cache entries.
        
        Args:
            pattern: Optional pattern to match keys
            
        Returns:
            Number of entries cleared
        """
        async with self._lock:
            if pattern is None:
                count = len(self._memory_cache)
                self._memory_cache.clear()
                self.logger.info(f"Cleared all cache entries ({count})")
                return count
            
            # Clear entries matching pattern
            keys_to_delete = [k for k in self._memory_cache.keys() if pattern in k]
            for key in keys_to_delete:
                del self._memory_cache[key]
            
            self.logger.info(f"Cleared {len(keys_to_delete)} cache entries matching '{pattern}'")
            return len(keys_to_delete)
    
    async def get_or_set(self, key: str, factory: callable, ttl: Optional[int] = None) -> Any:
        """
        Get value from cache or set it using factory function.
        
        Args:
            key: Cache key
            factory: Function to generate value if not cached
            ttl: Time to live in seconds
            
        Returns:
            Cached or generated value
        """
        value = await self.get(key)
        if value is not None:
            return value
        
        # Generate value using factory
        if asyncio.iscoroutinefunction(factory):
            value = await factory()
        else:
            value = factory()
        
        await self.set(key, value, ttl)
        return value
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics.
        
        Returns:
            Cache statistics
        """
        now = datetime.utcnow()
        total_entries = len(self._memory_cache)
        expired_entries = sum(
            1 for entry in self._memory_cache.values()
            if now > entry['expires_at']
        )
        
        return {
            "total_entries": total_entries,
            "expired_entries": expired_entries,
            "active_entries": total_entries - expired_entries,
            "memory_usage_mb": sum(
                len(pickle.dumps(entry['value']))
                for entry in self._memory_cache.values()
            ) / (1024 * 1024)
        }
    
    async def cleanup_expired(self) -> int:
        """
        Clean up expired cache entries.
        
        Returns:
            Number of entries cleaned up
        """
        now = datetime.utcnow()
        expired_keys = [
            key for key, entry in self._memory_cache.items()
            if now > entry['expires_at']
        ]
        
        async with self._lock:
            for key in expired_keys:
                del self._memory_cache[key]
        
        if expired_keys:
            self.logger.info(f"Cleaned up {len(expired_keys)} expired cache entries")
        
        return len(expired_keys)


# Global cache manager instance
cache_manager = CacheManager()
