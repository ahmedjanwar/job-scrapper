"""
Tests for utility functions
"""

import unittest
import tempfile
import os
from pathlib import Path
from src.utils.rate_limiter import RateLimiter
from src.utils.data_exporter import DataExporter
from src.data_models.job_posting import JobPosting

class TestRateLimiter(unittest.TestCase):
    def test_rate_limiter_init(self):
        """Test rate limiter initialization"""
        limiter = RateLimiter(2.0)
        self.assertEqual(limiter.requests_per_second, 2.0)
        self.assertIsNone(limiter.last_request_time)
    
    def test_rate_limiter_set_rate(self):
        """Test rate limit setting"""
        limiter = RateLimiter(1.0)
        limiter.set_rate(5.0)
        self.assertEqual(limiter.requests_per_second, 5.0)
    
    def test_get_delay(self):
        """Test delay calculation"""
        limiter = RateLimiter(2.0)
        self.assertEqual(limiter.get_delay(), 0.5)

class TestDataExporter(unittest.TestCase):
    def setUp(self):
        # Create temporary directory for tests
        self.test_dir = tempfile.mkdtemp()
        self.exporter = DataExporter(self.test_dir)
        
        # Create sample job data
        self.sample_jobs = [
            JobPosting(
                title="Python Developer",
                company="Tech Corp",
                location="Remote",
                description="Python development role",
                source="Indeed"
            ),
            JobPosting(
                title="Data Scientist",
                company="Data Corp",
                location="New York",
                description="Data analysis role",
                source="LinkedIn"
            )
        ]
    
    def tearDown(self):
        # Clean up temporary directory
        import shutil
        shutil.rmtree(self.test_dir)
    
    def test_exporter_init(self):
        """Test exporter initialization"""
        self.assertEqual(self.exporter.output_dir, Path(self.test_dir))
    
    def test_export_csv(self):
        """Test CSV export"""
        filepath = self.exporter.export_csv(self.sample_jobs, "test_jobs.csv")
        self.assertTrue(os.path.exists(filepath))
        self.assertTrue(filepath.endswith('.csv'))
    
    def test_export_json(self):
        """Test JSON export"""
        filepath = self.exporter.export_json(self.sample_jobs, "test_jobs.json")
        self.assertTrue(os.path.exists(filepath))
        self.assertTrue(filepath.endswith('.json'))
    
    def test_export_excel(self):
        """Test Excel export"""
        filepath = self.exporter.export_excel(self.sample_jobs, "test_jobs.xlsx")
        self.assertTrue(os.path.exists(filepath))
        self.assertTrue(filepath.endswith('.xlsx'))
    
    def test_export_all_formats(self):
        """Test export to all formats"""
        results = self.exporter.export_all_formats(self.sample_jobs, "test_all")
        
        self.assertIn('csv', results)
        self.assertIn('json', results)
        self.assertIn('excel', results)
        
        for filepath in results.values():
            self.assertTrue(os.path.exists(filepath))
    
    def test_get_export_stats(self):
        """Test export statistics"""
        stats = self.exporter.get_export_stats(self.sample_jobs)
        
        self.assertEqual(stats['total_jobs'], 2)
        self.assertEqual(stats['unique_companies'], 2)
        self.assertEqual(stats['unique_locations'], 2)
        self.assertEqual(len(stats['sources']), 2)
        self.assertIn('Indeed', stats['sources'])
        self.assertIn('LinkedIn', stats['sources'])

if __name__ == '__main__':
    unittest.main() 