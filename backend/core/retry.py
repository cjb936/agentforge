"""
Retry mechanisms and error recovery
"""

import asyncio
from typing import Callable, Any, Optional, Dict
from datetime import datetime, timedelta
import structlog
from enum import Enum

logger = structlog.get_logger()


class RetryStrategy(Enum):
    """Retry strategies"""
    FIXED = "fixed"  # Fixed delay between retries
    EXPONENTIAL = "exponential"  # Exponential backoff
    LINEAR = "linear"  # Linear backoff
    CUSTOM = "custom"  # Custom delay function


class RetryConfig:
    """Configuration for retry behavior"""
    
    def __init__(
        self,
        max_retries: int = 3,
        initial_delay: float = 1.0,
        max_delay: float = 60.0,
        strategy: RetryStrategy = RetryStrategy.EXPONENTIAL,
        jitter: bool = True,
        retryable_errors: Optional[list] = None
    ):
        self.max_retries = max_retries
        self.initial_delay = initial_delay
        self.max_delay = max_delay
        self.strategy = strategy
        self.jitter = jitter
        self.retryable_errors = retryable_errors or []
    
    def calculate_delay(self, attempt: int) -> float:
        """Calculate delay for retry attempt"""
        if self.strategy == RetryStrategy.FIXED:
            delay = self.initial_delay
        elif self.strategy == RetryStrategy.EXPONENTIAL:
            delay = self.initial_delay * (2 ** attempt)
        elif self.strategy == RetryStrategy.LINEAR:
            delay = self.initial_delay * (attempt + 1)
        else:
            delay = self.initial_delay
        
        # Apply max delay
        delay = min(delay, self.max_delay)
        
        # Add jitter if enabled
        if self.jitter:
            import random
            jitter_amount = delay * 0.1  # 10% jitter
            delay += random.uniform(-jitter_amount, jitter_amount)
            delay = max(0, delay)
        
        return delay


async def retry_with_backoff(
    func: Callable,
    *args,
    config: Optional[RetryConfig] = None,
    on_retry: Optional[Callable] = None,
    **kwargs
) -> Any:
    """
    Retry a function with configurable backoff
    
    Args:
        func: Async function to retry
        *args: Positional arguments for func
        config: Retry configuration
        on_retry: Callback called on each retry
        **kwargs: Keyword arguments for func
    
    Returns:
        Result of successful function call
    
    Raises:
        Last exception if all retries fail
    """
    if config is None:
        config = RetryConfig()
    
    last_exception = None
    
    for attempt in range(config.max_retries + 1):
        try:
            result = await func(*args, **kwargs)
            if attempt > 0:
                logger.info(
                    "retry_success",
                    function=func.__name__,
                    attempts=attempt + 1
                )
            return result
            
        except Exception as e:
            last_exception = e
            
            # Check if error is retryable
            if config.retryable_errors:
                error_type = type(e).__name__
                if error_type not in config.retryable_errors:
                    logger.warning(
                        "error_not_retryable",
                        error_type=error_type,
                        function=func.__name__
                    )
                    raise
            
            # Check if we should retry
            if attempt < config.max_retries:
                delay = config.calculate_delay(attempt)
                
                logger.warning(
                    "retry_attempt",
                    function=func.__name__,
                    attempt=attempt + 1,
                    max_retries=config.max_retries + 1,
                    delay=delay,
                    error=str(e)
                )
                
                # Call retry callback if provided
                if on_retry:
                    await on_retry(attempt, delay, e)
                
                await asyncio.sleep(delay)
            else:
                logger.error(
                    "retry_exhausted",
                    function=func.__name__,
                    attempts=attempt + 1,
                    error=str(e)
                )
    
    # All retries exhausted
    raise last_exception


class CircuitBreakerOpenError(Exception):
    """Exception raised when circuit breaker is open"""
    pass


class CircuitBreaker:
    """Circuit breaker pattern for fault tolerance"""
    
    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_timeout: float = 60.0,
        half_open_max_calls: int = 3
    ):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.half_open_max_calls = half_open_max_calls
        
        self.failure_count = 0
        self.last_failure_time: Optional[datetime] = None
        self.state = "closed"  # closed, open, half_open
        self.half_open_calls = 0
    
    async def call(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with circuit breaker"""
        # Check circuit state
        if self.state == "open":
            if self.last_failure_time:
                time_since_failure = (datetime.utcnow() - self.last_failure_time).total_seconds()
                if time_since_failure >= self.recovery_timeout:
                    # Transition to half-open
                    self.state = "half_open"
                    self.half_open_calls = 0
                    logger.info("circuit_breaker_half_open")
                else:
                    raise CircuitBreakerOpenError(
                        f"Circuit breaker is OPEN. Retry after {self.recovery_timeout - time_since_failure:.1f} seconds"
                    )
        
        try:
            result = await func(*args, **kwargs)
            
            # Success - reset failure count
            if self.state == "half_open":
                self.half_open_calls += 1
                if self.half_open_calls >= self.half_open_max_calls:
                    self.state = "closed"
                    self.failure_count = 0
                    logger.info("circuit_breaker_closed")
            else:
                self.failure_count = 0
            
            return result
            
        except Exception as e:
            self.failure_count += 1
            self.last_failure_time = datetime.utcnow()
            
            if self.failure_count >= self.failure_threshold:
                self.state = "open"
                logger.error(
                    "circuit_breaker_opened",
                    failure_count=self.failure_count
                )
            
            raise


class ErrorRecovery:
    """Error recovery strategies"""
    
    @staticmethod
    async def with_fallback(
        primary_func: Callable,
        fallback_func: Callable,
        *args,
        **kwargs
    ) -> Any:
        """Execute primary function, fallback to secondary on error"""
        try:
            return await primary_func(*args, **kwargs)
        except Exception as e:
            logger.warning(
                "primary_function_failed",
                error=str(e),
                falling_back=True
            )
            return await fallback_func(*args, **kwargs)
    
    @staticmethod
    async def with_timeout(
        func: Callable,
        timeout: float,
        *args,
        **kwargs
    ) -> Any:
        """Execute function with timeout"""
        try:
            return await asyncio.wait_for(func(*args, **kwargs), timeout=timeout)
        except asyncio.TimeoutError:
            logger.error("function_timeout", timeout=timeout)
            raise Exception(f"Function timed out after {timeout} seconds")
    
    @staticmethod
    async def with_graceful_degradation(
        func: Callable,
        default_value: Any,
        *args,
        **kwargs
    ) -> Any:
        """Execute function, return default value on error"""
        try:
            return await func(*args, **kwargs)
        except Exception as e:
            logger.warning(
                "graceful_degradation",
                error=str(e),
                returning_default=True
            )
            return default_value

