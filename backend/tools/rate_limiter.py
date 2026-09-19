# backend/tools/rate_limiter.py
import asyncio
import time


class TokenBucketRateLimiter:
    """Thread-safe and async-safe token bucket rate limiter."""

    def __init__(self, rate: float):
        """
        rate: Maximum requests per second allowed.
        """
        self.rate = rate
        self.capacity = max(1.0, rate)
        self.tokens = self.capacity
        self.last_update = time.monotonic()
        self._lock = asyncio.Lock()

    async def acquire(self):
        """Blocks asynchronously until a token becomes available."""
        async with self._lock:
            while True:
                now = time.monotonic()
                elapsed = now - self.last_update
                self.last_update = now

                # Add generated tokens
                self.tokens = min(self.capacity, self.tokens + (elapsed * self.rate))

                if self.tokens >= 1.0:
                    self.tokens -= 1.0
                    return
                
                # Compute wait time for the next token
                needed = 1.0 - self.tokens
                wait_time = needed / self.rate
                await asyncio.sleep(wait_time)