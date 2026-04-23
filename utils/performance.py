"""
Performance profiling and monitoring utilities
"""
import time
import functools
from typing import Callable, Any
from utils.logger import performance_logger
from config import Config


class PerformanceMonitor:
    """Monitor and profile function execution"""
    
    _timings: dict = {}
    
    @classmethod
    def profile(cls, func: Callable) -> Callable:
        """Decorator to profile function execution time"""
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            if not Config.ENABLE_PROFILING:
                return func(*args, **kwargs)
            
            func_name = func.__name__
            start_time = time.perf_counter()
            
            try:
                result = func(*args, **kwargs)
                return result
            finally:
                elapsed = time.perf_counter() - start_time
                cls._record_timing(func_name, elapsed)
                
                performance_logger.info(
                    f"Function execution completed",
                    extra={
                        "function": func_name,
                        "elapsed_seconds": elapsed,
                        "args_count": len(args),
                        "kwargs_count": len(kwargs)
                    }
                )
        
        return wrapper
    
    @classmethod
    def _record_timing(cls, func_name: str, elapsed: float) -> None:
        """Record timing data"""
        if func_name not in cls._timings:
            cls._timings[func_name] = {
                "count": 0,
                "total": 0.0,
                "min": float("inf"),
                "max": 0.0,
            }
        
        stats = cls._timings[func_name]
        stats["count"] += 1
        stats["total"] += elapsed
        stats["min"] = min(stats["min"], elapsed)
        stats["max"] = max(stats["max"], elapsed)
    
    @classmethod
    def get_stats(cls) -> dict:
        """Get performance statistics"""
        stats = {}
        for func_name, timings in cls._timings.items():
            stats[func_name] = {
                "count": timings["count"],
                "total_seconds": timings["total"],
                "avg_seconds": timings["total"] / timings["count"] if timings["count"] > 0 else 0,
                "min_seconds": timings["min"] if timings["min"] != float("inf") else 0,
                "max_seconds": timings["max"],
            }
        return stats
    
    @classmethod
    def reset(cls) -> None:
        """Reset all timing data"""
        cls._timings.clear()


class StageTimer:
    """Context manager for timing code blocks"""
    
    def __init__(self, stage_name: str):
        self.stage_name = stage_name
        self.start_time = None
        self.elapsed = None
    
    def __enter__(self):
        self.start_time = time.perf_counter()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.elapsed = time.perf_counter() - self.start_time
        performance_logger.info(
            f"Stage completed",
            extra={
                "stage": self.stage_name,
                "elapsed_seconds": self.elapsed,
                "error": exc_type.__name__ if exc_type else None
            }
        )


def batch_process(items: list, batch_size: int = None, func: Callable = None):
    """
    Process items in batches
    
    Args:
        items: List of items to process
        batch_size: Size of each batch
        func: Optional function to apply to each batch
        
    Yields:
        Batches of items
    """
    batch_size = batch_size or Config.BATCH_SIZE
    for i in range(0, len(items), batch_size):
        batch = items[i:i + batch_size]
        if func:
            yield func(batch)
        else:
            yield batch


def measure_latency(stage_name: str):
    """
    Decorator to measure and log latency
    
    Args:
        stage_name: Name of the stage being measured
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            with StageTimer(stage_name) as timer:
                result = func(*args, **kwargs)
            return result
        return wrapper
    return decorator
