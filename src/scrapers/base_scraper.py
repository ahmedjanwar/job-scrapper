from abc import ABC, abstractmethod
import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from ..utils.rate_limiter import RateLimiter
from ..utils.logger import Logger
from ..data_models.job_posting import JobPosting
from typing import List, Dict, Any

class BaseScraper(ABC):
    def __init__(self, base_url: str, rate_limit: float = 1.0):
        self.base_url = base_url
        self.session = requests.Session()
        self.rate_limiter = RateLimiter(rate_limit)
        self.logger = Logger()
        self.ua = UserAgent()
        
        # Set default headers
        self.session.headers.update({
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
    
    @abstractmethod
    def search_jobs(self, query: str, location: str, **kwargs) -> List[JobPosting]:
        """Search for jobs based on query and location"""
        pass
    
    @abstractmethod
    def parse_job_posting(self, job_element) -> JobPosting:
        """Parse individual job posting element"""
        pass
    
    def get_page(self, url: str) -> BeautifulSoup:
        """Get and parse a web page with rate limiting"""
        self.rate_limiter.wait()
        
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            # Rotate user agent
            self.session.headers['User-Agent'] = self.ua.random
            
            return BeautifulSoup(response.content, 'html.parser')
        except requests.RequestException as e:
            self.logger.error(f"Error fetching page {url}: {e}")
            raise
    
    def get_page_with_retry(self, url: str, max_retries: int = 3) -> BeautifulSoup:
        """Get page with retry mechanism"""
        for attempt in range(max_retries):
            try:
                return self.get_page(url)
            except requests.RequestException as e:
                if attempt == max_retries - 1:
                    raise
                self.logger.warning(f"Attempt {attempt + 1} failed, retrying...")
                self.rate_limiter.wait()
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text content"""
        if not text:
            return ""
        
        # Remove extra whitespace and normalize
        cleaned = ' '.join(text.strip().split())
        return cleaned
    
    def extract_text_safe(self, element, selector: str = None, default: str = "") -> str:
        """Safely extract text from an element"""
        try:
            if selector:
                found = element.select_one(selector)
                if found:
                    return self.clean_text(found.get_text())
            else:
                return self.clean_text(element.get_text())
        except Exception as e:
            self.logger.debug(f"Error extracting text: {e}")
        
        return default
    
    def extract_attribute_safe(self, element, attribute: str, selector: str = None, default: str = "") -> str:
        """Safely extract attribute from an element"""
        try:
            if selector:
                found = element.select_one(selector)
                if found:
                    return found.get(attribute, default)
            else:
                return element.get(attribute, default)
        except Exception as e:
            self.logger.debug(f"Error extracting attribute: {e}")
        
        return default
    
    def set_rate_limit(self, requests_per_second: float):
        """Update the rate limit"""
        self.rate_limiter.set_rate(requests_per_second)
    
    def get_session_info(self) -> Dict[str, Any]:
        """Get information about the current session"""
        return {
            'base_url': self.base_url,
            'rate_limit': self.rate_limiter.get_delay(),
            'user_agent': self.session.headers.get('User-Agent'),
            'cookies_count': len(self.session.cookies)
        } 