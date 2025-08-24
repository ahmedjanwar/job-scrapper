import pandas as pd
import json
from pathlib import Path
from typing import List
from ..data_models.job_posting import JobPosting

class DataExporter:
    def __init__(self, output_dir: str = "data/scraped_jobs"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def export_csv(self, jobs: List[JobPosting], filename: str = None) -> str:
        """Export jobs to CSV format"""
        if not filename:
            filename = f"jobs_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        df = pd.DataFrame([job.to_dict() for job in jobs])
        filepath = self.output_dir / filename
        df.to_csv(filepath, index=False)
        return str(filepath)
    
    def export_json(self, jobs: List[JobPosting], filename: str = None) -> str:
        """Export jobs to JSON format"""
        if not filename:
            filename = f"jobs_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        filepath = self.output_dir / filename
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump([job.to_dict() for job in jobs], f, default=str, indent=2, ensure_ascii=False)
        return str(filepath)
    
    def export_excel(self, jobs: List[JobPosting], filename: str = None) -> str:
        """Export jobs to Excel format"""
        if not filename:
            filename = f"jobs_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        df = pd.DataFrame([job.to_dict() for job in jobs])
        filepath = self.output_dir / filename
        df.to_excel(filepath, index=False, engine='openpyxl')
        return str(filepath)
    
    def export_all_formats(self, jobs: List[JobPosting], base_filename: str = None) -> dict:
        """Export jobs to all available formats"""
        if not base_filename:
            base_filename = f"jobs_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}"
        
        results = {}
        results['csv'] = self.export_csv(jobs, f"{base_filename}.csv")
        results['json'] = self.export_json(jobs, f"{base_filename}.json")
        results['excel'] = self.export_excel(jobs, f"{base_filename}.xlsx")
        
        return results
    
    def get_export_stats(self, jobs: List[JobPosting]) -> dict:
        """Get statistics about the jobs to be exported"""
        if not jobs:
            return {"total_jobs": 0}
        
        companies = set(job.company for job in jobs)
        locations = set(job.location for job in jobs)
        sources = set(job.source for job in jobs if job.source)
        
        return {
            "total_jobs": len(jobs),
            "unique_companies": len(companies),
            "unique_locations": len(locations),
            "sources": list(sources),
            "companies": list(companies),
            "locations": list(locations)
        } 