import sys
from pathlib import Path
from loguru import logger
from typing import Optional

class Logger:
    def __init__(self, log_file: Optional[str] = None, level: str = "INFO"):
        # Remove default handler
        logger.remove()
        
        # Add console handler
        logger.add(
            sys.stdout,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
            level=level
        )
        
        # Add file handler if log_file is specified
        if log_file:
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            logger.add(
                log_file,
                format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
                level=level,
                rotation="10 MB",
                retention="7 days"
            )
    
    def info(self, message: str):
        """Log info message"""
        logger.info(message)
    
    def error(self, message: str):
        """Log error message"""
        logger.error(message)
    
    def warning(self, message: str):
        """Log warning message"""
        logger.warning(message)
    
    def debug(self, message: str):
        """Log debug message"""
        logger.debug(message)
    
    def success(self, message: str):
        """Log success message"""
        logger.success(message)
    
    def critical(self, message: str):
        """Log critical message"""
        logger.critical(message) 