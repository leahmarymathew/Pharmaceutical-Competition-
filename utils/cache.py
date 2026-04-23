"""
Caching layer with in-memory and Redis support
"""
import json
import hashlib
import time
from typing import Any, Optional
from abc import ABC, abstractmethod
from config import Config

try:
    import redis
    HAS_REDIS = True
except ImportError:
    HAS_REDIS = False


class Cache(ABC):
    """Abstract cache interface"""
    
    @abstractmethod
    def get(self, key: str) -> Optional[Any]:
        pass
    
    @abstractmethod
    def set(self, key: str, value: Any, ttl: int = None) -> None:
        pass
    
    @abstractmethod
    def delete(self, key: str) -> None:
        pass
    
    @abstractmethod
    def clear(self) -> None:
        pass
    
    @staticmethod
    def _generate_key(prefix: str, *args, **kwargs) -> str:
        """Generate cache key from arguments"""
        key_data = json.dumps({
            "args": args,
            "kwargs": sorted(kwargs.items())
        }, sort_keys=True, default=str)
        key_hash = hashlib.md5(key_data.encode()).hexdigest()
        return f"{prefix}:{key_hash}"


class InMemoryCache(Cache):
    """In-memory cache implementation"""
    
    def __init__(self):
        self._cache: dict = {}
        self._expiry: dict = {}
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache if not expired"""
        if key in self._cache:
            if key in self._expiry and self._expiry[key] < time.time():
                del self._cache[key]
                del self._expiry[key]
                return None
            return self._cache[key]
        return None
    
    def set(self, key: str, value: Any, ttl: int = None) -> None:
        """Set value in cache with optional TTL"""
        self._cache[key] = value
        if ttl:
            self._expiry[key] = time.time() + ttl
    
    def delete(self, key: str) -> None:
        """Delete key from cache"""
        self._cache.pop(key, None)
        self._expiry.pop(key, None)
    
    def clear(self) -> None:
        """Clear all cache"""
        self._cache.clear()
        self._expiry.clear()
    
    def get_stats(self) -> dict:
        """Get cache statistics"""
        return {
            "size": len(self._cache),
            "memory_bytes": sum(
                len(str(v).encode()) for v in self._cache.values()
            )
        }


class RedisCache(Cache):
    """Redis cache implementation"""
    
    def __init__(self, host: str = None, port: int = None, db: int = None):
        if not HAS_REDIS:
            raise ImportError("redis package required for RedisCache")
        
        self.client = redis.Redis(
            host=host or Config.REDIS_HOST,
            port=port or Config.REDIS_PORT,
            db=db or Config.REDIS_DB,
            decode_responses=True
        )
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from Redis"""
        value = self.client.get(key)
        if value:
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        return None
    
    def set(self, key: str, value: Any, ttl: int = None) -> None:
        """Set value in Redis with optional TTL"""
        try:
            serialized = json.dumps(value, default=str)
            if ttl:
                self.client.setex(key, ttl, serialized)
            else:
                self.client.set(key, serialized)
        except (json.JSONEncodeError, Exception) as e:
            print(f"Cache set error: {e}")
    
    def delete(self, key: str) -> None:
        """Delete key from Redis"""
        self.client.delete(key)
    
    def clear(self) -> None:
        """Clear all cache in current DB"""
        self.client.flushdb()


class CacheManager:
    """Cache manager that selects appropriate backend"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            if Config.USE_REDIS and HAS_REDIS:
                cls._instance.cache = RedisCache()
            else:
                cls._instance.cache = InMemoryCache()
        return cls._instance
    
    def get(self, key: str) -> Optional[Any]:
        return self.cache.get(key)
    
    def set(self, key: str, value: Any, ttl: int = None) -> None:
        ttl = ttl or Config.CACHE_TTL
        self.cache.set(key, value, ttl)
    
    def delete(self, key: str) -> None:
        self.cache.delete(key)
    
    def clear(self) -> None:
        self.cache.clear()
    
    def cache_result(self, prefix: str, ttl: int = None):
        """Decorator to cache function results"""
        def decorator(func):
            def wrapper(*args, **kwargs):
                cache_key = Cache._generate_key(prefix, *args, **kwargs)
                cached = self.get(cache_key)
                if cached is not None:
                    return cached
                
                result = func(*args, **kwargs)
                self.set(cache_key, result, ttl)
                return result
            return wrapper
        return decorator


# Global cache manager
cache_manager = CacheManager()
