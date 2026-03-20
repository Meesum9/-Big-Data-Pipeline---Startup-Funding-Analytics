"""
Database connection and utilities for Big Data Pipeline
"""

import sqlalchemy
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import pandas as pd
import logging
from typing import Optional, List, Dict, Any
from contextlib import contextmanager

try:
    # Works when imported as part of the `src` package (e.g. `src.database`)
    from .config import Config
except ImportError:
    # Works when `database.py` is imported as a standalone module (e.g. Streamlit
    # app adds `src/` to `sys.path` and does `import database`).
    from config import Config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    """Manages database connections and operations"""
    
    def __init__(self):
        self.engine = None
        self.SessionLocal = None
        self._initialize_connection()
    
    def _initialize_connection(self):
        """Initialize database connection"""
        try:
            Config.validate_config()
            self.engine = create_engine(
                Config.DATABASE_URL,
                pool_pre_ping=True,
                pool_recycle=300,
                echo=False  # Set to True for SQL debugging
            )
            self.SessionLocal = sessionmaker(bind=self.engine)
            logger.info("Database connection established successfully")
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            raise
    
    @contextmanager
    def get_session(self):
        """Get database session with automatic cleanup"""
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Database session error: {e}")
            raise
        finally:
            session.close()
    
    def execute_query(self, query: str, params: Optional[Dict] = None) -> pd.DataFrame:
        """Execute SQL query and return DataFrame"""
        try:
            with self.engine.connect() as conn:
                result = pd.read_sql_query(text(query), conn, params=params)
                logger.info(f"Query executed successfully, returned {len(result)} rows")
                return result
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            raise
    
    def execute_raw_sql(self, sql: str, params: Optional[Dict] = None):
        """Execute raw SQL (for DDL, inserts, updates)"""
        try:
            with self.engine.connect() as conn:
                conn.execute(text(sql), params or {})
                conn.commit()
                logger.info("SQL executed successfully")
        except Exception as e:
            logger.error(f"Error executing SQL: {e}")
            raise
    
    def insert_dataframe(self, df: pd.DataFrame, table_name: str, 
                        if_exists: str = 'append', method: str = 'multi') -> int:
        """
        Insert DataFrame into database table
        
        Args:
            df: DataFrame to insert
            table_name: Target table name
            if_exists: 'fail', 'replace', 'append'
            method: 'multi', 'None'
            
        Returns:
            Number of rows inserted
        """
        try:
            rows_before = self.execute_query(f"SELECT COUNT(*) as count FROM {table_name}").iloc[0]['count']
            
            df.to_sql(
                table_name,
                self.engine,
                if_exists=if_exists,
                index=False,
                method=method,
                chunksize=Config.BATCH_SIZE
            )
            
            rows_after = self.execute_query(f"SELECT COUNT(*) as count FROM {table_name}").iloc[0]['count']
            rows_inserted = rows_after - rows_before
            
            logger.info(f"Inserted {rows_inserted} rows into {table_name}")
            return rows_inserted
            
        except Exception as e:
            logger.error(f"Error inserting DataFrame: {e}")
            raise
    
    def table_exists(self, table_name: str) -> bool:
        """Check if table exists"""
        try:
            query = """
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name = :table_name
            );
            """
            result = self.execute_query(query, {'table_name': table_name})
            return result.iloc[0]['exists']
        except Exception as e:
            logger.error(f"Error checking table existence: {e}")
            return False
    
    def get_table_info(self, table_name: str) -> Dict[str, Any]:
        """Get table information"""
        try:
            # Get row count
            count_query = f"SELECT COUNT(*) as count FROM {table_name}"
            row_count = self.execute_query(count_query).iloc[0]['count']
            
            # Get column info
            columns_query = """
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_name = :table_name
            ORDER BY ordinal_position
            """
            columns = self.execute_query(columns_query, {'table_name': table_name})
            
            return {
                'table_name': table_name,
                'row_count': row_count,
                'columns': columns.to_dict('records')
            }
        except Exception as e:
            logger.error(f"Error getting table info: {e}")
            return {}
    
    def initialize_database(self, sql_file_path: str):
        """Initialize database with SQL schema"""
        try:
            with open(sql_file_path, 'r') as file:
                sql_content = file.read()
            
            self.execute_raw_sql(sql_content)
            logger.info("Database initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
            raise

# Global database manager instance
db_manager = DatabaseManager()
