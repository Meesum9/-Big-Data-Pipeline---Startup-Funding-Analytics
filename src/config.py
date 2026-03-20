"""
Configuration management for Big Data Pipeline
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Database configuration"""
    
    # PostgreSQL configuration
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_PORT = int(os.getenv('DB_PORT', 5432))
    DB_NAME = os.getenv('DB_NAME', 'startup_funding')
    DB_USER = os.getenv('DB_USER', 'postgres')
    DB_PASSWORD = os.getenv('DB_PASSWORD', 'password')
    
    # Database connection string
    DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    
    # Streamlit configuration
    STREAMLIT_PORT = int(os.getenv('STREAMLIT_PORT', 8501))
    
    # Data configuration
    DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
    RAW_DATA_PATH = os.path.join(DATA_DIR, 'raw')
    PROCESSED_DATA_PATH = os.path.join(DATA_DIR, 'processed')
    
    # ETL configuration
    BATCH_SIZE = 1000
    MAX_RETRIES = 3
    
    # Data quality thresholds
    MIN_FUNDING_AMOUNT = 1000  # Minimum funding amount in USD
    MAX_FUNDING_AMOUNT = 10_000_000_000  # Maximum funding amount in USD
    
    @classmethod
    def validate_config(cls):
        """Validate required configuration"""
        required_vars = ['DB_HOST', 'DB_NAME', 'DB_USER', 'DB_PASSWORD']
        missing_vars = [var for var in required_vars if not getattr(cls, var)]
        
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {missing_vars}")
        
        return True
