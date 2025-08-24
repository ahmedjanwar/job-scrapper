"""
Tests for job scrapers
"""

import unittest
from unittest.mock import Mock, patch
from src.scrapers.indeed_scraper import IndeedScraper
from src.scrapers.linkedin_scraper import LinkedInScraper
from src.data_models.job_posting import JobPosting

class TestIndeedScraper(unittest.TestCase):
    def setUp(self):
        self.scraper = IndeedScraper()
    
    def test_init(self):
        """Test scraper initialization"""
        self.assertEqual(self.scraper.base_url, "https://www.indeed.com")
        self.assertIsNotNone(self.scraper.session)
        self.assertIsNotNone(self.scraper.rate_limiter)
    
    def test_build_search_url(self):
        """Test search URL building"""
        url = self.scraper._build_search_url("Python Developer", "Remote", 0)
        self.assertIn("Python+Developer", url)
        self.assertIn("Remote", url)
        self.assertIn("start=0", url)
    
    def test_clean_text(self):
        """Test text cleaning"""
        dirty_text = "  Python   Developer  "
        clean_text = self.scraper.clean_text(dirty_text)
        self.assertEqual(clean_text, "Python Developer")

class TestLinkedInScraper(unittest.TestCase):
    def setUp(self):
        self.scraper = LinkedInScraper()
    
    def test_init(self):
        """Test scraper initialization"""
        self.assertEqual(self.scraper.base_url, "https://www.linkedin.com")
        self.assertIsNotNone(self.scraper.session)
        self.assertIsNotNone(self.scraper.rate_limiter)
    
    def test_build_search_url(self):
        """Test search URL building"""
        url = self.scraper._build_search_url("Data Scientist", "New York", 0)
        self.assertIn("Data+Scientist", url)
        self.assertIn("New+York", url)
        self.assertIn("start=0", url)

class TestJobPosting(unittest.TestCase):
    def test_job_posting_creation(self):
        """Test JobPosting object creation"""
        job = JobPosting(
            title="Python Developer",
            company="Tech Corp",
            location="Remote",
            description="Python development role"
        )
        
        self.assertEqual(job.title, "Python Developer")
        self.assertEqual(job.company, "Tech Corp")
        self.assertEqual(job.location, "Remote")
        self.assertEqual(job.description, "Python development role")
        self.assertIsNotNone(job.scraped_at)
    
    def test_to_dict(self):
        """Test conversion to dictionary"""
        job = JobPosting(
            title="Developer",
            company="Company",
            location="Location",
            description="Description"
        )
        
        job_dict = job.to_dict()
        self.assertIsInstance(job_dict, dict)
        self.assertIn('title', job_dict)
        self.assertIn('company', job_dict)
        self.assertIn('scraped_at', job_dict)

if __name__ == '__main__':
    unittest.main() 