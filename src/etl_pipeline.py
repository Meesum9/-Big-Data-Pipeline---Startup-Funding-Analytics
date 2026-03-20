"""
ETL Pipeline for Big Data Pipeline Project
Handles data extraction, transformation, and loading
"""

import os
import pandas as pd
import logging
from typing import Dict, List, Optional
from datetime import datetime
import kagglehub
from kagglehub import KaggleDatasetAdapter
from pathlib import Path

try:
    # Preferred: package imports when running as `python -m src.etl_pipeline`
    from .config import Config
    from .database import db_manager
    from .data_cleaner import DataCleaner
except ImportError:
    # Fallback: allow running when callers add `src/` to `sys.path` and import
    # modules as top-level (similar to the Streamlit dashboard approach).
    from config import Config
    from database import db_manager
    from data_cleaner import DataCleaner

logger = logging.getLogger(__name__)

class ETLPipeline:
    """Main ETL pipeline for startup funding data"""
    
    def __init__(self):
        self.data_cleaner = DataCleaner()
        self.ensure_data_directories()
    
    def ensure_data_directories(self):
        """Ensure data directories exist"""
        os.makedirs(Config.RAW_DATA_PATH, exist_ok=True)
        os.makedirs(Config.PROCESSED_DATA_PATH, exist_ok=True)
    
    def extract_from_kaggle(self, dataset_name: str, file_name: Optional[str] = None) -> pd.DataFrame:
        """
        Extract data from Kaggle dataset using kagglehub
        
        Args:
            dataset_name: Kaggle dataset name (e.g., 'justinas/startup-investments')
            file_name: Specific file to load (optional, will auto-detect if None)
            
        Returns:
            DataFrame with extracted data
        """
        try:
            logger.info(f"Extracting data from Kaggle dataset: {dataset_name}")
            
            # If no file specified, try to load the main dataset file
            if file_name is None:
                # Try to load the dataset without specifying file path
                # This will work for datasets with a single main file
                try:
                    df = kagglehub.load_dataset(
                        KaggleDatasetAdapter.PANDAS,
                        dataset_name,
                        "",
                        pandas_kwargs={"low_memory": False}
                    )
                    logger.info(f"Successfully loaded dataset with {len(df)} records")
                    return df
                except Exception as e:
                    logger.warning(f"Could not load dataset directly: {e}")
                    
                    # Try to find available files
                    logger.info("Attempting to find available files in dataset...")
                    # Note: kagglehub doesn't have a direct file listing API
                    # We'll try common file names
                    common_files = [
                        "investments.csv",
                        "startup_data.csv", 
                        "funding.csv",
                        "data.csv",
                        "dataset.csv"
                    ]
                    
                    for test_file in common_files:
                        try:
                            df = kagglehub.load_dataset(
                                KaggleDatasetAdapter.PANDAS,
                                dataset_name,
                                test_file,
                                pandas_kwargs={"low_memory": False}
                            )
                            logger.info(f"Successfully loaded file '{test_file}' with {len(df)} records")
                            return df
                        except Exception:
                            continue
                    
                    raise FileNotFoundError("Could not find a suitable file in the dataset")
            else:
                # Load specific file
                df = kagglehub.load_dataset(
                    KaggleDatasetAdapter.PANDAS,
                    dataset_name,
                    file_name,
                    pandas_kwargs={"low_memory": False}
                )
                logger.info(f"Successfully loaded file '{file_name}' with {len(df)} records")
                return df
            
        except Exception as e:
            logger.error(f"Error extracting data from Kaggle: {e}")
            raise
    
    def extract_from_csv(self, file_path: str) -> pd.DataFrame:
        """
        Extract data from CSV file
        
        Args:
            file_path: Path to CSV file
            
        Returns:
            DataFrame with extracted data
        """
        try:
            logger.info(f"Extracting data from CSV: {file_path}")
            
            # Try different encodings
            encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
            
            for encoding in encodings:
                try:
                    df = pd.read_csv(file_path, encoding=encoding)
                    logger.info(f"Successfully read CSV with encoding: {encoding}")
                    break
                except UnicodeDecodeError:
                    continue
            else:
                raise ValueError("Could not read CSV with any encoding")
            
            logger.info(f"Extracted {len(df)} records from CSV")
            return df
            
        except Exception as e:
            logger.error(f"Error extracting from CSV: {e}")
            raise
    
    def transform_data(self, df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
        """
        Transform raw data into structured format for database
        
        Args:
            df: Raw DataFrame
            
        Returns:
            Dictionary of transformed DataFrames for each table
        """
        try:
            logger.info("Starting data transformation")
            
            # Clean the data
            df_clean = self.data_cleaner.clean_startup_data(df)
            
            # Generate data quality report
            quality_report = self.data_cleaner.validate_data_quality(df_clean)
            logger.info(f"Data quality report: {quality_report}")
            
            # Transform into separate tables
            transformed_data = {}
            
            # Startups table
            if 'name' in df_clean.columns:
                startups_df = df_clean[['name']].copy()
                if 'founded_year' in df_clean.columns:
                    startups_df['founded_year'] = df_clean['founded_year']
                if 'headquarters_location' in df_clean.columns:
                    startups_df['headquarters_location'] = df_clean['headquarters_location']
                if 'description' in df_clean.columns:
                    startups_df['description'] = df_clean['description']
                if 'employee_count' in df_clean.columns:
                    startups_df['employee_count'] = df_clean['employee_count']
                
                # Remove duplicates
                startups_df = startups_df.drop_duplicates(subset=['name'])
                startups_df = startups_df.dropna(subset=['name'])
                transformed_data['startups'] = startups_df
            
            # Funding rounds table
            funding_columns = ['name', 'deal_stage', 'announced_date', 'raised_amount_usd', 'valuation_usd']
            available_funding_columns = [col for col in funding_columns if col in df_clean.columns]
            
            if len(available_funding_columns) >= 2:  # Need at least name and one other field
                funding_df = df_clean[available_funding_columns].copy()
                funding_df = funding_df.dropna(subset=['name'])
                transformed_data['funding_rounds_raw'] = funding_df
            
            # Industries table (if industry information is available)
            industry_columns = [col for col in df_clean.columns if 'industry' in col.lower() or 'sector' in col.lower()]
            if industry_columns:
                industries_df = df_clean[industry_columns].copy()
                # Extract unique industries
                all_industries = set()
                for col in industry_columns:
                    unique_industries = df_clean[col].dropna().unique()
                    all_industries.update(unique_industries)
                
                industries_list = [{'name': industry} for industry in all_industries if industry]
                if industries_list:
                    transformed_data['industries'] = pd.DataFrame(industries_list)
            
            logger.info(f"Transformation completed. Created {len(transformed_data)} dataframes")
            return transformed_data
            
        except Exception as e:
            logger.error(f"Error transforming data: {e}")
            raise
    
    def load_data(self, transformed_data: Dict[str, pd.DataFrame]) -> bool:
        """
        Load transformed data into database
        
        Args:
            transformed_data: Dictionary of DataFrames to load
            
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info("Starting data loading")
            
            # Load startups first (other tables reference it)
            if 'startups' in transformed_data:
                logger.info("Loading startups data")
                db_manager.insert_dataframe(transformed_data['startups'], 'startups')
            
            # Load industries
            if 'industries' in transformed_data:
                logger.info("Loading industries data")
                db_manager.insert_dataframe(transformed_data['industries'], 'industries')
            
            # Load funding rounds (need to map startup names to IDs)
            if 'funding_rounds_raw' in transformed_data:
                logger.info("Loading funding rounds data")
                self._load_funding_rounds(transformed_data['funding_rounds_raw'])
            
            logger.info("Data loading completed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            return False
    
    def _load_funding_rounds(self, funding_df: pd.DataFrame):
        """Load funding rounds with proper foreign key relationships"""
        try:
            # Get startup ID mapping
            startup_query = "SELECT id, name FROM startups"
            startups_df = db_manager.execute_query(startup_query)
            startup_mapping = dict(zip(startups_df['name'], startups_df['id']))
            
            # Map startup names to IDs
            funding_df['startup_id'] = funding_df['name'].map(startup_mapping)
            
            # Remove rows with invalid startup references
            funding_df = funding_df.dropna(subset=['startup_id'])
            
            # Prepare funding rounds dataframe
            funding_rounds_columns = ['startup_id', 'deal_stage', 'announced_date', 'raised_amount_usd', 'valuation_usd']
            available_columns = [col for col in funding_rounds_columns if col in funding_df.columns]
            
            if available_columns:
                funding_to_load = funding_df[available_columns].copy()
                funding_to_load['startup_id'] = funding_to_load['startup_id'].astype(int)
                
                db_manager.insert_dataframe(funding_to_load, 'funding_rounds')
                logger.info(f"Loaded {len(funding_to_load)} funding rounds")
            
        except Exception as e:
            logger.error(f"Error loading funding rounds: {e}")
            raise
    
    def run_pipeline(self, source_type: str = 'kaggle', source_path: str = None) -> bool:
        """
        Run the complete ETL pipeline
        
        Args:
            source_type: 'kaggle' or 'csv'
            source_path: Dataset name or file path
            
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info("Starting ETL pipeline")
            start_time = datetime.now()
            
            # Extract
            if source_type == 'kaggle':
                raw_data = self.extract_from_kaggle(source_path)
            elif source_type == 'csv':
                raw_data = self.extract_from_csv(source_path)
            else:
                raise ValueError(f"Unsupported source type: {source_type}")
            
            # Transform
            transformed_data = self.transform_data(raw_data)
            
            # Load
            success = self.load_data(transformed_data)
            
            # Log completion
            end_time = datetime.now()
            duration = end_time - start_time
            
            if success:
                logger.info(f"ETL pipeline completed successfully in {duration}")
                return True
            else:
                logger.error("ETL pipeline failed during loading phase")
                return False
                
        except Exception as e:
            logger.error(f"ETL pipeline failed: {e}")
            return False
    
    def get_pipeline_status(self) -> Dict[str, any]:
        """Get current pipeline status and database statistics"""
        try:
            status = {
                'database_connected': True,
                'tables': {},
                'last_updated': datetime.now().isoformat()
            }
            
            # Get table information
            tables = ['startups', 'funding_rounds', 'industries', 'investors']
            
            for table in tables:
                if db_manager.table_exists(table):
                    status['tables'][table] = db_manager.get_table_info(table)
                else:
                    status['tables'][table] = {'exists': False}
            
            return status
            
        except Exception as e:
            logger.error(f"Error getting pipeline status: {e}")
            return {
                'database_connected': False,
                'error': str(e),
                'last_updated': datetime.now().isoformat()
            }

# Global ETL pipeline instance
etl_pipeline = ETLPipeline()
