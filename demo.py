#!/usr/bin/env python3
"""
Demo script for Job Scraper Tool
This script demonstrates the tool's capabilities using sample data
"""

from src.data_models.job_posting import JobPosting
from src.utils.data_exporter import DataExporter
from src.utils.logger import Logger
from datetime import datetime, timedelta
import random

def create_sample_jobs():
    """Create sample job data for demonstration"""
    
    companies = [
        "TechCorp", "DataFlow Inc", "Innovation Labs", "Digital Solutions", 
        "Future Systems", "Smart Tech", "Cloud Corp", "AI Innovations"
    ]
    
    locations = [
        "Remote", "New York, NY", "San Francisco, CA", "Austin, TX",
        "Seattle, WA", "Boston, MA", "Denver, CO", "Chicago, IL"
    ]
    
    job_titles = [
        "Python Developer", "Data Scientist", "Software Engineer", 
        "Machine Learning Engineer", "DevOps Engineer", "Frontend Developer",
        "Backend Developer", "Full Stack Developer", "Data Engineer",
        "Product Manager", "UX Designer", "QA Engineer"
    ]
    
    job_types = [
        "Full-time", "Part-time", "Contract", "Internship", "Freelance"
    ]
    
    experience_levels = [
        "Entry Level", "Mid Level", "Senior", "Lead", "Principal"
    ]
    
    sample_jobs = []
    
    for i in range(20):
        # Randomize job details
        company = random.choice(companies)
        location = random.choice(locations)
        title = random.choice(job_titles)
        job_type = random.choice(job_types)
        experience = random.choice(experience_levels)
        
        # Create random posted date (within last 30 days)
        days_ago = random.randint(0, 30)
        posted_date = datetime.now() - timedelta(days=days_ago)
        
        # Create job posting
        job = JobPosting(
            title=title,
            company=company,
            location=location,
            description=f"Exciting opportunity for a {title} at {company}. Join our dynamic team and work on cutting-edge projects.",
            salary=f"${random.randint(60, 200)}K - ${random.randint(80, 300)}K",
            job_type=job_type,
            experience_level=experience,
            skills=["Python", "JavaScript", "SQL", "Git", "AWS"],
            posted_date=posted_date,
            application_url=f"https://example.com/jobs/{i+1}",
            source=random.choice(["Indeed", "LinkedIn", "Glassdoor"])
        )
        
        sample_jobs.append(job)
    
    return sample_jobs

def demo_data_export():
    """Demonstrate data export capabilities"""
    
    logger = Logger()
    logger.info("🚀 Starting Job Scraper Tool Demo")
    logger.info("=" * 50)
    
    # Create sample jobs
    logger.info("📊 Creating sample job data...")
    jobs = create_sample_jobs()
    logger.success(f"Created {len(jobs)} sample jobs")
    
    # Display sample jobs
    logger.info("\n📋 Sample Jobs:")
    for i, job in enumerate(jobs[:5]):
        logger.info(f"  {i+1}. {job.title} at {job.company} - {job.location}")
        logger.info(f"     Salary: {job.salary} | Type: {job.job_type}")
    
    # Initialize exporter
    exporter = DataExporter()
    
    # Export to different formats
    logger.info("\n💾 Exporting data to different formats...")
    
    # CSV export
    csv_file = exporter.export_csv(jobs, "demo_jobs.csv")
    logger.success(f"CSV exported to: {csv_file}")
    
    # JSON export
    json_file = exporter.export_json(jobs, "demo_jobs.json")
    logger.success(f"JSON exported to: {json_file}")
    
    # Excel export
    excel_file = exporter.export_excel(jobs, "demo_jobs.xlsx")
    logger.success(f"Excel exported to: {excel_file}")
    
    # Export all formats
    all_formats = exporter.export_all_formats(jobs, "demo_all_formats")
    logger.success("All formats exported successfully!")
    
    # Display statistics
    stats = exporter.get_export_stats(jobs)
    logger.info("\n📈 Export Statistics:")
    logger.info(f"  Total jobs: {stats['total_jobs']}")
    logger.info(f"  Unique companies: {stats['unique_companies']}")
    logger.info(f"  Unique locations: {stats['unique_locations']}")
    logger.info(f"  Sources: {', '.join(stats['sources'])}")
    
    # Show file locations
    logger.info("\n📁 Files saved to:")
    for fmt, filepath in all_formats.items():
        logger.info(f"  {fmt.upper()}: {filepath}")
    
    logger.success("\n✅ Demo completed successfully!")
    logger.info("Check the data/scraped_jobs/ directory for exported files.")
    
    return jobs

def demo_filtering_and_search():
    """Demonstrate filtering and search capabilities"""
    
    logger = Logger()
    logger.info("\n🔍 Demonstrating filtering and search capabilities...")
    
    # Create sample jobs
    jobs = create_sample_jobs()
    
    # Filter by location
    remote_jobs = [job for job in jobs if "Remote" in job.location]
    logger.info(f"Remote jobs: {len(remote_jobs)}")
    
    # Filter by company
    tech_jobs = [job for job in jobs if "Tech" in job.company]
    logger.info(f"Tech company jobs: {len(tech_jobs)}")
    
    # Filter by experience level
    senior_jobs = [job for job in jobs if "Senior" in job.experience_level]
    logger.info(f"Senior level jobs: {len(senior_jobs)}")
    
    # Filter by source
    indeed_jobs = [job for job in jobs if job.source == "Indeed"]
    linkedin_jobs = [job for job in jobs if job.source == "LinkedIn"]
    logger.info(f"Indeed jobs: {len(indeed_jobs)}")
    logger.info(f"LinkedIn jobs: {len(linkedin_jobs)}")
    
    # Search by title keywords
    python_jobs = [job for job in jobs if "Python" in job.title]
    data_jobs = [job for job in jobs if "Data" in job.title]
    logger.info(f"Python jobs: {len(python_jobs)}")
    logger.info(f"Data jobs: {len(data_jobs)}")
    
    logger.success("Filtering demo completed!")

if __name__ == "__main__":
    print("🎯 Job Scraper Tool - Interactive Demo")
    print("=" * 50)
    
    try:
        # Run main demo
        jobs = demo_data_export()
        
        # Run filtering demo
        demo_filtering_and_search()
        
        print("\n" + "=" * 50)
        print("🎉 Demo completed successfully!")
        print("📁 Check the 'data/scraped_jobs/' directory for exported files")
        print("📚 See QUICKSTART.md for real usage instructions")
        print("🔧 Run 'python main.py --help' to see command line options")
        
    except Exception as e:
        print(f"\n❌ Demo failed with error: {e}")
        print("Make sure you have installed all dependencies:")
        print("  pip install -r requirements.txt") 