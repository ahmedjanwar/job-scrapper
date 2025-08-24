# Quick Start Guide - Job Scraper Tool

Get up and running with the Job Scraper Tool in minutes!

## 🚀 Installation

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd job-scrapper
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

## 🎯 Quick Examples

### Basic Usage - Command Line
```bash
# Search for Python Developer jobs in Remote locations
python main.py --query "Python Developer" --location "Remote"

# Search for Data Scientist jobs in New York (3 pages)
python main.py --query "Data Scientist" --location "New York" --max-pages 3

# Search from all sources and export to all formats
python main.py --query "Software Engineer" --location "San Francisco" --source all --format all
```

### Basic Usage - Python Script
```python
from src.scrapers.indeed_scraper import IndeedScraper
from src.utils.data_exporter import DataExporter

# Initialize scraper
scraper = IndeedScraper()

# Search for jobs
jobs = scraper.search_jobs("Python Developer", "Remote", max_pages=2)

# Export results
exporter = DataExporter()
csv_file = exporter.export_csv(jobs, "python_jobs.csv")
print(f"Jobs exported to: {csv_file}")
```

### Run Example Scripts
```bash
# Run the included examples
python example.py
```

## 📊 Output

The tool exports job data in multiple formats:
- **CSV**: Easy to open in Excel/Google Sheets
- **JSON**: For data processing and APIs
- **Excel**: Native Excel format with formatting

Files are saved to `data/scraped_jobs/` directory.

## ⚙️ Configuration

Edit `config.yaml` to customize:
- Rate limits for each scraper
- Maximum pages to scrape
- Output directory
- Logging settings

## 🔧 Troubleshooting

### Common Issues

1. **No jobs found**: 
   - Check your internet connection
   - Verify query and location spelling
   - Try reducing max-pages

2. **Rate limiting errors**:
   - Increase delays in config.yaml
   - Use fewer pages per search

3. **Import errors**:
   - Ensure virtual environment is activated
   - Reinstall requirements: `pip install -r requirements.txt`

### Getting Help

- Check the logs in `logs/scraper.log`
- Run with `--verbose` flag for detailed output
- Review the full documentation in `readme.md`

## 🚨 Important Notes

- **Respect rate limits**: Don't overwhelm job sites
- **Check terms of service**: Ensure compliance with target websites
- **Use responsibly**: This tool is for educational and personal use

## 📈 Next Steps

- Customize scrapers for specific job boards
- Add database storage for job data
- Implement job filtering and search
- Create web interface for easier usage

---

**Ready to start scraping?** Run the basic example above and check the `data/scraped_jobs/` directory for your results! 