from .base_scraper import BaseScraper
from ..data_models.job_posting import JobPosting
from ..utils.logger import Logger
import re
from datetime import datetime
from typing import List, Optional
from urllib.parse import quote_plus

class LinkedInScraper(BaseScraper):
    def __init__(self, rate_limit: float = 0.5):
        super().__init__("https://www.linkedin.com", rate_limit)
        self.logger = Logger()
    
    def search_jobs(self, query: str, location: str, **kwargs) -> List[JobPosting]:
        """Search for jobs on LinkedIn"""
        jobs = []
        max_pages = kwargs.get('max_pages', 3)
        
        self.logger.info(f"Searching LinkedIn for: {query} in {location}")
        
        for page in range(max_pages):
            try:
                url = self._build_search_url(query, location, page)
                self.logger.info(f"Scraping LinkedIn page {page + 1}: {url}")
                
                soup = self.get_page(url)
                job_elements = self._find_job_elements(soup)
                
                if not job_elements:
                    self.logger.warning(f"No job elements found on LinkedIn page {page + 1}")
                    break
                
                page_jobs = 0
                for job_element in job_elements:
                    try:
                        job = self.parse_job_posting(job_element)
                        if job:
                            jobs.append(job)
                            page_jobs += 1
                    except Exception as e:
                        self.logger.error(f"Error parsing LinkedIn job element: {e}")
                        continue
                
                self.logger.info(f"LinkedIn page {page + 1}: Found {page_jobs} jobs")
                
                # If no jobs found on this page, stop paginating
                if page_jobs == 0:
                    break
                    
            except Exception as e:
                self.logger.error(f"Error scraping LinkedIn page {page + 1}: {e}")
                break
        
        self.logger.success(f"LinkedIn scraping completed. Total jobs found: {len(jobs)}")
        return jobs
    
    def parse_job_posting(self, job_element) -> Optional[JobPosting]:
        """Parse individual job posting element from LinkedIn"""
        try:
            # Extract job title
            title = self.extract_text_safe(
                job_element, 
                'h3.base-search-card__title, a.base-card__full-link'
            )
            
            # Extract company name
            company = self.extract_text_safe(
                job_element, 
                'h4.base-search-card__subtitle, span.job-search-card__company'
            )
            
            # Extract location
            location = self.extract_text_safe(
                job_element, 
                'span.job-search-card__location, div.base-search-card__metadata'
            )
            
            # Extract job description snippet
            description = self.extract_text_safe(
                job_element, 
                'div.base-search-card__snippet, span.job-search-card__snippet'
            )
            
            # Extract job type
            job_type = self.extract_text_safe(
                job_element, 
                'span.job-search-card__job-type, div.base-search-card__metadata'
            )
            
            # Extract application URL
            application_url = self.extract_attribute_safe(
                job_element, 
                'href', 
                'a.base-card__full-link, a.job-search-card__link'
            )
            
            if application_url and not application_url.startswith('http'):
                application_url = f"https://www.linkedin.com{application_url}"
            
            # Extract posted date
            posted_date = self._extract_posted_date(job_element)
            
            # Create job posting
            job = JobPosting(
                title=title or "N/A",
                company=company or "N/A",
                location=location or "N/A",
                description=description or "N/A",
                job_type=job_type if job_type else None,
                posted_date=posted_date,
                application_url=application_url,
                source="LinkedIn"
            )
            
            return job
            
        except Exception as e:
            self.logger.error(f"Error parsing LinkedIn job posting: {e}")
            return None
    
    def _find_job_elements(self, soup) -> List:
        """Find job posting elements in the LinkedIn page"""
        # Try multiple selectors as LinkedIn's structure can vary
        selectors = [
            'li.base-card',
            'div.base-card',
            'div[data-job-id]',
            'li.job-search-card',
            'div.job-search-card'
        ]
        
        for selector in selectors:
            elements = soup.select(selector)
            if elements:
                return elements
        
        return []
    
    def _build_search_url(self, query: str, location: str, page: int) -> str:
        """Build LinkedIn job search URL"""
        query_encoded = quote_plus(query)
        location_encoded = quote_plus(location)
        start = page * 25  # LinkedIn shows 25 jobs per page
        
        return f"{self.base_url}/jobs/search/?keywords={query_encoded}&location={location_encoded}&start={start}"
    
    def _extract_posted_date(self, job_element) -> Optional[datetime]:
        """Extract the posted date from LinkedIn job element"""
        try:
            date_text = self.extract_text_safe(
                job_element, 
                'time.job-search-card__listdate, span.job-search-card__listdate'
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
            elif 'weeks ago' in date_text:
                # Extract number of weeks
                match = re.search(r'(\d+)\s*weeks?\s*ago', date_text)
                if match:
                    from datetime import timedelta
                    weeks = int(match.group(1))
                    return datetime.now() - timedelta(weeks=weeks)
            
            return None
            
        except Exception as e:
            self.logger.debug(f"Error extracting LinkedIn posted date: {e}")
            return None
    
    def get_job_details(self, job_url: str) -> Optional[JobPosting]:
        """Get detailed job information from a specific LinkedIn job page"""
        try:
            soup = self.get_page(job_url)
            
            # Extract detailed information
            title = self.extract_text_safe(soup, 'h1.top-card-layout__title')
            company = self.extract_text_safe(soup, 'a.topcard__org-name-link, span.topcard__org-name-text')
            location = self.extract_text_safe(soup, 'span.topcard__flavor--bullet')
            
            # Extract full description
            description_elem = soup.select_one('div.show-more-less-html, div.description__text')
            description = self.extract_text_safe(description_elem) if description_elem else ""
            
            # Extract job type and other metadata
            metadata_elements = soup.select('div.description__job-criteria-item')
            job_type = None
            experience_level = None
            
            for elem in metadata_elements:
                label = self.extract_text_safe(elem, 'h3.description__job-criteria-subheader')
                value = self.extract_text_safe(elem, 'span.description__job-criteria-text')
                
                if 'seniority' in label.lower():
                    experience_level = value
                elif 'employment type' in label.lower():
                    job_type = value
            
            job = JobPosting(
                title=title or "N/A",
                company=company or "N/A",
                location=location or "N/A",
                description=description or "N/A",
                job_type=job_type,
                experience_level=experience_level,
                application_url=job_url,
                source="LinkedIn"
            )
            
            return job
            
        except Exception as e:
            self.logger.error(f"Error getting LinkedIn job details from {job_url}: {e}")
            return None 