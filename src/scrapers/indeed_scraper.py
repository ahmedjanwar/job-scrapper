from .base_scraper import BaseScraper
from ..data_models.job_posting import JobPosting
from ..utils.logger import Logger
import re
from datetime import datetime
from typing import List, Optional
from urllib.parse import quote_plus

class IndeedScraper(BaseScraper):
    def __init__(self, rate_limit: float = 1.0):
        super().__init__("https://www.indeed.com", rate_limit)
        self.logger = Logger()
    
    def search_jobs(self, query: str, location: str, **kwargs) -> List[JobPosting]:
        """Search for jobs on Indeed"""
        jobs = []
        max_pages = kwargs.get('max_pages', 5)
        
        self.logger.info(f"Searching Indeed for: {query} in {location}")
        
        for page in range(max_pages):
            try:
                url = self._build_search_url(query, location, page)
                self.logger.info(f"Scraping page {page + 1}: {url}")
                
                soup = self.get_page(url)
                job_elements = self._find_job_elements(soup)
                
                if not job_elements:
                    self.logger.warning(f"No job elements found on page {page + 1}")
                    break
                
                page_jobs = 0
                for job_element in job_elements:
                    try:
                        job = self.parse_job_posting(job_element)
                        if job:
                            jobs.append(job)
                            page_jobs += 1
                    except Exception as e:
                        self.logger.error(f"Error parsing job element: {e}")
                        continue
                
                self.logger.info(f"Page {page + 1}: Found {page_jobs} jobs")
                
                # If no jobs found on this page, stop paginating
                if page_jobs == 0:
                    break
                    
            except Exception as e:
                self.logger.error(f"Error scraping page {page + 1}: {e}")
                break
        
        self.logger.success(f"Indeed scraping completed. Total jobs found: {len(jobs)}")
        return jobs
    
    def parse_job_posting(self, job_element) -> Optional[JobPosting]:
        """Parse individual job posting element from Indeed"""
        try:
            # Extract job title
            title = self.extract_text_safe(
                job_element, 
                'h2.jobTitle a[data-jk], h2.jobTitle span[title], h2.jobTitle a'
            )
            
            if not title:
                title = self.extract_text_safe(job_element, 'h2.jobTitle')
            
            # Extract company name
            company = self.extract_text_safe(
                job_element, 
                'span.companyName, div.companyName'
            )
            
            # Extract location
            location = self.extract_text_safe(
                job_element, 
                'div.companyLocation, span.companyLocation'
            )
            
            # Extract job description snippet
            description = self.extract_text_safe(
                job_element, 
                'div.job-snippet, span.job-snippet'
            )
            
            # Extract salary if available
            salary = self.extract_text_safe(
                job_element, 
                'div.salary-snippet, span.salary-snippet'
            )
            
            # Extract job type
            job_type = self.extract_text_safe(
                job_element, 
                'div.jobType, span.jobType'
            )
            
            # Extract application URL
            application_url = self.extract_attribute_safe(
                job_element, 
                'href', 
                'h2.jobTitle a[data-jk], h2.jobTitle a'
            )
            
            if application_url and not application_url.startswith('http'):
                application_url = f"https://www.indeed.com{application_url}"
            
            # Extract posted date
            posted_date = self._extract_posted_date(job_element)
            
            # Create job posting
            job = JobPosting(
                title=title or "N/A",
                company=company or "N/A",
                location=location or "N/A",
                description=description or "N/A",
                salary=salary if salary else None,
                job_type=job_type if job_type else None,
                posted_date=posted_date,
                application_url=application_url,
                source="Indeed"
            )
            
            return job
            
        except Exception as e:
            self.logger.error(f"Error parsing job posting: {e}")
            return None
    
    def _find_job_elements(self, soup) -> List:
        """Find job posting elements in the page"""
        # Try multiple selectors as Indeed's structure can vary
        selectors = [
            'div.job_seen_beacon',
            'div.job_seen_beacon[data-jk]',
            'div[data-jk]',
            'div.job_seen_beacon',
            'div[class*="job_seen_beacon"]'
        ]
        
        for selector in selectors:
            elements = soup.select(selector)
            if elements:
                return elements
        
        return []
    
    def _build_search_url(self, query: str, location: str, page: int) -> str:
        """Build Indeed search URL"""
        query_encoded = quote_plus(query)
        location_encoded = quote_plus(location)
        start = page * 10
        
        return f"{self.base_url}/jobs?q={query_encoded}&l={location_encoded}&start={start}"
    
    def _extract_posted_date(self, job_element) -> Optional[datetime]:
        """Extract the posted date from job element"""
        try:
            date_text = self.extract_text_safe(
                job_element, 
                'span.date, div.date, span[class*="date"]'
            )
            
            if not date_text:
                return None
            
            # Parse common date formats
            date_text = date_text.lower().strip()
            
            if 'today' in date_text:
                return datetime.now()
            elif 'yesterday' in date_text:
                from datetime import timedelta
                return datetime.now() - timedelta(days=1)
            elif 'days ago' in date_text:
                # Extract number of days
                match = re.search(r'(\d+)\s*days?\s*ago', date_text)
                if match:
                    from datetime import timedelta
                    days = int(match.group(1))
                    return datetime.now() - timedelta(days=days)
            elif 'hours ago' in date_text:
                # Extract number of hours
                match = re.search(r'(\d+)\s*hours?\s*ago', date_text)
                if match:
                    from datetime import timedelta
                    hours = int(match.group(1))
                    return datetime.now() - timedelta(hours=hours)
            
            return None
            
        except Exception as e:
            self.logger.debug(f"Error extracting posted date: {e}")
            return None
    
    def get_job_details(self, job_url: str) -> Optional[JobPosting]:
        """Get detailed job information from a specific job page"""
        try:
            soup = self.get_page(job_url)
            
            # Extract detailed information
            title = self.extract_text_safe(soup, 'h1.jobsearch-JobInfoHeader-title')
            company = self.extract_text_safe(soup, 'div[data-company-name]')
            location = self.extract_text_safe(soup, 'div[data-testid="jobsearch-JobInfoHeader-locationText"]')
            
            # Extract full description
            description_elem = soup.select_one('div#jobDescriptionText, div.jobsearch-jobDescriptionText')
            description = self.extract_text_safe(description_elem) if description_elem else ""
            
            # Extract salary
            salary = self.extract_text_safe(soup, 'div[data-testid="jobsearch-JobInfoHeader-salaryText"]')
            
            job = JobPosting(
                title=title or "N/A",
                company=company or "N/A",
                location=location or "N/A",
                description=description or "N/A",
                salary=salary if salary else None,
                application_url=job_url,
                source="Indeed"
            )
            
            return job
            
        except Exception as e:
            self.logger.error(f"Error getting job details from {job_url}: {e}")
            return None 