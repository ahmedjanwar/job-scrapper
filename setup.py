#!/usr/bin/env python3
"""
Setup script for Job Scraper Tool
"""

from setuptools import setup, find_packages
import os

# Read the README file
def read_readme():
    with open("readme.md", "r", encoding="utf-8") as fh:
        return fh.read()

# Read requirements
def read_requirements():
    with open("requirements.txt", "r", encoding="utf-8") as fh:
        return [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="job-scraper-tool",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="A comprehensive Python tool for scraping job postings from various job boards",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/job-scraper-tool",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Internet :: WWW/HTTP :: Browsers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Text Processing :: Markup :: HTML",
    ],
    python_requires=">=3.8",
    install_requires=read_requirements(),
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-cov>=2.0",
            "black>=21.0",
            "flake8>=3.8",
            "mypy>=0.800",
        ],
    },
    entry_points={
        "console_scripts": [
            "job-scraper=main:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
    keywords="job-scraper, web-scraping, indeed, linkedin, jobs, career",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/job-scraper-tool/issues",
        "Source": "https://github.com/yourusername/job-scraper-tool",
        "Documentation": "https://github.com/yourusername/job-scraper-tool#readme",
    },
) 