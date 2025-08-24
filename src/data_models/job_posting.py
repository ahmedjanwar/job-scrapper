from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List

@dataclass
class JobPosting:
    title: str
    company: str
    location: str
    description: str
    salary: Optional[str] = None
    job_type: Optional[str] = None
    experience_level: Optional[str] = None
    skills: Optional[List[str]] = None
    posted_date: Optional[datetime] = None
    application_url: Optional[str] = None
    source: Optional[str] = None
    scraped_at: datetime = None
    
    def __post_init__(self):
        if self.scraped_at is None:
            self.scraped_at = datetime.now()
    
    def to_dict(self) -> dict:
        """Convert job posting to dictionary"""
        return {
            'title': self.title,
            'company': self.company,
            'location': self.location,
            'description': self.description,
            'salary': self.salary,
            'job_type': self.job_type,
            'experience_level': self.experience_level,
            'skills': self.skills,
            'posted_date': self.posted_date.isoformat() if self.posted_date else None,
            'application_url': self.application_url,
            'source': self.source,
            'scraped_at': self.scraped_at.isoformat()
        }
    
    def __str__(self) -> str:
        return f"{self.title} at {self.company} - {self.location}" 