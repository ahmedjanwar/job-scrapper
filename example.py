#!/usr/bin/env python3
"""
Simple example script demonstrating the Job Scraper Tool
"""

from src.scrapers.indeed_scraper import IndeedScraper
from src.utils.data_exporter import DataExporter
from src.utils.logger import Logger

def simple_example():
    """Simple example of using the job scraper"""
    
    # Initialize logger
    logger = Logger()
    logger.info("Starting simple job scraper example")
    
    # Initialize scraper
    scraper = IndeedScraper(rate_limit=1.0)
    
    # Search for jobs
    query = "Python Developer"
    location = "Remote"
    
    logger.info(f"Searching for: {query} in {location}")
    
    try:
        # Scrape jobs (limit to 2 pages for demo)
        jobs = scraper.search_jobs(query, location, max_pages=2)
        
        if jobs:
            logger.success(f"Found {len(jobs)} jobs!")
            
            # Display first few jobs
            for i, job in enumerate(jobs[:3]):
                logger.info(f"Job {i+1}: {job.title} at {job.company} - {job.location}")
            
            # Export to CSV
            exporter = DataExporter()
            csv_file = exporter.export_csv(jobs, "python_developer_jobs.csv")
            logger.success(f"Jobs exported to: {csv_file}")
            
        else:
            logger.warning("No jobs found")
            
    except Exception as e:
        logger.error(f"Error during scraping: {e}")

def multi_source_example():
    """Example using multiple sources"""
    
    logger = Logger()
    logger.info("Starting multi-source job scraper example")
    
    from src.scrapers.linkedin_scraper import LinkedInScraper
    
    # Initialize scrapers
    indeed_scraper = IndeedScraper(rate_limit=1.0)
    linkedin_scraper = LinkedInScraper(rate_limit=0.5)
    
    query = "Data Scientist"
    location = "New York"
    
    all_jobs = []
    
    # Scrape from Indeed
    try:
        logger.info("Scraping from Indeed...")
        indeed_jobs = indeed_scraper.search_jobs(query, location, max_pages=1)
        all_jobs.extend(indeed_jobs)
        logger.success(f"Indeed: Found {len(indeed_jobs)} jobs")
    except Exception as e:
        logger.error(f"Indeed error: {e}")
    
    # Scrape from LinkedIn
    try:
        logger.info("Scraping from LinkedIn...")
        linkedin_jobs = linkedin_scraper.search_jobs(query, location, max_pages=1)
        all_jobs.extend(linkedin_jobs)
        logger.success(f"LinkedIn: Found {len(linkedin_jobs)} jobs")
    except Exception as e:
        logger.error(f"LinkedIn error: {e}")
    
    if all_jobs:
        # Remove duplicates
        unique_jobs = []
        seen = set()
        for job in all_jobs:
            key = (job.title.lower(), job.company.lower(), job.location.lower())
            if key not in seen:
                seen.add(key)
                unique_jobs.append(job)
        
        logger.info(f"Total unique jobs: {len(unique_jobs)}")
        
        # Export to multiple formats
        exporter = DataExporter()
        results = exporter.export_all_formats(unique_jobs, "data_scientist_jobs")
        
        logger.success("Exported to all formats:")
        for fmt, filepath in results.items():
            logger.info(f"  {fmt.upper()}: {filepath}")
    else:
        logger.warning("No jobs found from any source")

if __name__ == "__main__":
    print("Job Scraper Tool - Example Scripts")
    print("=" * 40)
    
    print("\n1. Simple Indeed Scraper Example")
    print("-" * 30)
    simple_example()
    
    print("\n" + "=" * 40)
    print("\n2. Multi-Source Scraper Example")
    print("-" * 30)
    multi_source_example()
    
    print("\n" + "=" * 40)
    print("\nExamples completed! Check the data/scraped_jobs/ directory for exported files.") 