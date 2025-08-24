import time
from typing import Optional

class RateLimiter:
    def __init__(self, requests_per_second: float = 1.0):
        self.requests_per_second = requests_per_second
        self.last_request_time: Optional[float] = None
    
    def wait(self):
        """Wait if necessary to respect rate limits"""
        if self.last_request_time is not None:
            elapsed = time.time() - self.last_request_time
            min_interval = 1.0 / self.requests_per_second
            if elapsed < min_interval:
                time.sleep(min_interval - elapsed)
        self.last_request_time = time.time()
    
    def set_rate(self, requests_per_second: float):
        """Update the rate limit"""
        self.requests_per_second = requests_per_second
    
    def get_delay(self) -> float:
        """Get the current delay between requests in seconds"""
        return 1.0 / self.requests_per_second 