#!/usr/bin/env python3
"""
Job Scraper Tool - Main Application
A comprehensive tool for scraping job postings from various job boards
"""

import argparse
import sys
from pathlib import Path
from src.scrapers.indeed_scraper import IndeedScraper
from src.scrapers.linkedin_scraper import LinkedInScraper
from src.utils.data_exporter import DataExporter
from src.utils.logger import Logger
from src.config.settings import Settings

def main():
    """Main application entry point"""
    parser = argparse.ArgumentParser(
        description="Job Scraper Tool - Scrape jobs from various job boards",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --query "Python Developer" --location "Remote"
  python main.py --query "Data Scientist" --location "New York" --source indeed --max-pages 3
  python main.py --query "Software Engineer" --location "San Francisco" --source all --format all
        """
    )
    
    parser.add_argument(
        '--query', '-q',
        required=True,
        help='Job search query (e.g., "Python Developer", "Data Scientist")'
    )
    
    parser.add_argument(
        '--location', '-l',
        required=True,
        help='Job location (e.g., "Remote", "New York", "San Francisco")'
    )
    
    parser.add_argument(
        '--source', '-s',
        choices=['indeed', 'linkedin', 'all'],
        default='indeed',
        help='Job source to scrape (default: indeed)'
    )
    
    parser.add_argument(
        '--max-pages', '-p',
        type=int,
        default=3,
        help='Maximum number of pages to scrape per source (default: 3)'
    )
    
    parser.add_argument(
        '--format', '-f',
        choices=['csv', 'json', 'excel', 'all'],
        default='csv',
        help='Export format (default: csv)'
    )
    
    parser.add_argument(
        '--output', '-o',
        help='Output filename (without extension)'
    )
    
    parser.add_argument(
        '--config', '-c',
        default='config.yaml',
        help='Configuration file path (default: config.yaml)'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    
    args = parser.parse_args()
    
    try:
        # Load configuration
        settings = Settings(args.config)
        
        # Initialize logger
        log_config = settings.get_logging_config()
        log_level = "DEBUG" if args.verbose else log_config.get('level', 'INFO')
        log_file = log_config.get('file', 'logs/scraper.log')
        
        logger = Logger(log_file, log_level)
        logger.info("Starting Job Scraper Tool")
        logger.info(f"Search query: {args.query}")
        logger.info(f"Location: {args.location}")
        logger.info(f"Source: {args.source}")
        logger.info(f"Max pages: {args.max_pages}")
        
        # Initialize scrapers
        scrapers = []
        if args.source in ['indeed', 'all']:
            indeed_config = settings.get_scraper_config('indeed')
            indeed_scraper = IndeedScraper(
                rate_limit=indeed_config.get('rate_limit', 1.0)
            )
            scrapers.append(('Indeed', indeed_scraper))
        
        if args.source in ['linkedin', 'all']:
            linkedin_config = settings.get_scraper_config('linkedin')
            linkedin_scraper = LinkedInScraper(
                rate_limit=linkedin_config.get('rate_limit', 0.5)
            )
            scrapers.append(('LinkedIn', linkedin_scraper))
        
        if not scrapers:
            logger.error("No valid scrapers configured")
            sys.exit(1)
        
        # Scrape jobs from all sources
        all_jobs = []
        for source_name, scraper in scrapers:
            try:
                logger.info(f"Starting {source_name} scraper...")
                jobs = scraper.search_jobs(
                    args.query, 
                    args.location, 
                    max_pages=args.max_pages
                )
                all_jobs.extend(jobs)
                logger.success(f"{source_name}: Found {len(jobs)} jobs")
                
            except Exception as e:
                logger.error(f"Error with {source_name} scraper: {e}")
                continue
        
        if not all_jobs:
            logger.warning("No jobs found from any source")
            sys.exit(0)
        
        # Remove duplicates based on title, company, and location
        unique_jobs = []
        seen = set()
        for job in all_jobs:
            key = (job.title.lower(), job.company.lower(), job.location.lower())
            if key not in seen:
                seen.add(key)
                unique_jobs.append(job)
        
        logger.info(f"Total unique jobs found: {len(unique_jobs)}")
        
        # Initialize exporter
        export_config = settings.get_export_config()
        output_dir = export_config.get('output_directory', 'data/scraped_jobs')
        exporter = DataExporter(output_dir)
        
        # Export data
        if args.output:
            base_filename = args.output
        else:
            base_filename = f"{args.query.replace(' ', '_')}_{args.location.replace(' ', '_')}"
        
        if args.format == 'all':
            export_results = exporter.export_all_formats(unique_jobs, base_filename)
            logger.success("Data exported to all formats:")
            for fmt, filepath in export_results.items():
                logger.info(f"  {fmt.upper()}: {filepath}")
        else:
            if args.format == 'csv':
                filepath = exporter.export_csv(unique_jobs, f"{base_filename}.csv")
            elif args.format == 'json':
                filepath = exporter.export_json(unique_jobs, f"{base_filename}.json")
            elif args.format == 'excel':
                filepath = exporter.export_excel(unique_jobs, f"{base_filename}.xlsx")
            
            logger.success(f"Data exported to: {filepath}")
        
        # Display statistics
        stats = exporter.get_export_stats(unique_jobs)
        logger.info("Export Statistics:")
        logger.info(f"  Total jobs: {stats['total_jobs']}")
        logger.info(f"  Unique companies: {stats['unique_companies']}")
        logger.info(f"  Unique locations: {stats['unique_locations']}")
        logger.info(f"  Sources: {', '.join(stats['sources'])}")
        
        logger.success("Job scraping completed successfully!")
        
    except FileNotFoundError as e:
        print(f"Configuration error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        logger.info("Scraping interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 