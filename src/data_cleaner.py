"""
Data cleaning and transformation utilities for Big Data Pipeline
"""

import pandas as pd
import numpy as np
import re
import logging
from typing import Dict, List, Tuple, Optional
from datetime import datetime
from decimal import Decimal, InvalidOperation

logger = logging.getLogger(__name__)

class DataCleaner:
    """Handles data cleaning and transformation for startup funding data"""
    
    def __init__(self):
        self.deal_stage_mapping = {
            'seed': 'Seed',
            'pre-seed': 'Pre-Seed',
            'pre seed': 'Pre-Seed',
            'preseed': 'Pre-Seed',
            'angel': 'Angel',
            'series a': 'Series A',
            'series a+': 'Series A+',
            'series b': 'Series B',
            'series b+': 'Series B+',
            'series c': 'Series C',
            'series c+': 'Series C+',
            'series d': 'Series D',
            'series e': 'Series E',
            'series f': 'Series F',
            'series g': 'Series G',
            'series h': 'Series H',
            'venture': 'Venture',
            'venture round': 'Venture',
            'private equity': 'Private Equity',
            'pe': 'Private Equity',
            'ipo': 'IPO',
            'initial public offering': 'IPO',
            'public': 'IPO',
            'acquired': 'Acquired',
            'merger': 'Merger',
            'debt financing': 'Debt Financing',
            'convertible note': 'Convertible Note',
            'grant': 'Grant',
            'crowdfunding': 'Crowdfunding',
            'equity crowdfunding': 'Equity Crowdfunding'
        }
        
        self.currency_symbols = {
            '$': 'USD',
            '€': 'EUR',
            '£': 'GBP',
            '¥': 'JPY',
            '₹': 'INR',
            'C$': 'CAD',
            'A$': 'AUD',
            'R$': 'BRL',
            '₩': 'KRW',
            '₪': 'ILS'
        }
    
    def clean_currency_amount(self, amount_str: str) -> Tuple[float, str]:
        """
        Clean and standardize currency amounts
        
        Args:
            amount_str: Raw amount string (e.g., "$1.5M", "€2.3B", "£500K")
            
        Returns:
            Tuple of (amount_in_usd, currency_code)
        """
        if pd.isna(amount_str) or amount_str == '':
            return None, None
        
        try:
            # Convert to string and clean
            amount_str = str(amount_str).strip().upper()
            
            # Remove common formatting
            amount_str = amount_str.replace(',', '').replace(' ', '')
            
            # Extract currency symbol
            currency_code = 'USD'  # Default
            for symbol, code in self.currency_symbols.items():
                if symbol in amount_str:
                    currency_code = code
                    amount_str = amount_str.replace(symbol, '')
                    break
            
            # Handle multipliers (K, M, B, T)
            multiplier = 1
            if amount_str.endswith('K'):
                multiplier = 1_000
                amount_str = amount_str[:-1]
            elif amount_str.endswith('M'):
                multiplier = 1_000_000
                amount_str = amount_str[:-1]
            elif amount_str.endswith('B'):
                multiplier = 1_000_000_000
                amount_str = amount_str[:-1]
            elif amount_str.endswith('T'):
                multiplier = 1_000_000_000_000
                amount_str = amount_str[:-1]
            
            # Convert to float
            amount = float(amount_str)
            amount_in_units = amount * multiplier
            
            return amount_in_units, currency_code
            
        except (ValueError, TypeError, InvalidOperation) as e:
            logger.warning(f"Could not parse currency amount '{amount_str}': {e}")
            return None, None
    
    def standardize_deal_stage(self, deal_stage: str) -> str:
        """
        Standardize deal stage names
        
        Args:
            deal_stage: Raw deal stage string
            
        Returns:
            Standardized deal stage
        """
        if pd.isna(deal_stage) or deal_stage == '':
            return None
        
        try:
            # Clean and normalize
            deal_stage = str(deal_stage).strip().lower()
            
            # Remove extra characters and normalize
            deal_stage = re.sub(r'[^\w\s]', '', deal_stage)
            deal_stage = re.sub(r'\s+', ' ', deal_stage).strip()
            
            # Map to standard values
            return self.deal_stage_mapping.get(deal_stage, deal_stage.title())
            
        except Exception as e:
            logger.warning(f"Could not standardize deal stage '{deal_stage}': {e}")
            return None
    
    def clean_date(self, date_str: str) -> Optional[datetime]:
        """
        Clean and standardize dates
        
        Args:
            date_str: Raw date string
            
        Returns:
            Standardized datetime object or None
        """
        if pd.isna(date_str) or date_str == '':
            return None
        
        try:
            # Try multiple date formats
            date_formats = [
                '%Y-%m-%d',
                '%d-%m-%Y',
                '%m-%d-%Y',
                '%Y/%m/%d',
                '%d/%m/%Y',
                '%m/%d/%Y',
                '%Y-%m-%d %H:%M:%S',
                '%d-%m-%Y %H:%M:%S',
                '%m-%d-%Y %H:%M:%S'
            ]
            
            for fmt in date_formats:
                try:
                    return datetime.strptime(str(date_str), fmt)
                except ValueError:
                    continue
            
            # Try pandas date parsing as fallback
            return pd.to_datetime(date_str)
            
        except Exception as e:
            logger.warning(f"Could not parse date '{date_str}': {e}")
            return None
    
    def clean_text_field(self, text: str) -> Optional[str]:
        """
        Clean text fields
        
        Args:
            text: Raw text string
            
        Returns:
            Cleaned text string or None
        """
        if pd.isna(text) or text == '':
            return None
        
        try:
            # Convert to string and clean
            text = str(text).strip()
            
            # Remove extra whitespace
            text = re.sub(r'\s+', ' ', text)
            
            # Remove special characters but keep basic punctuation
            text = re.sub(r'[^\w\s\-.,!?&()\'"/]', '', text)
            
            # Return None if empty after cleaning
            return text if text else None
            
        except Exception as e:
            logger.warning(f"Could not clean text field '{text}': {e}")
            return None
    
    def clean_numeric_field(self, value, min_val: Optional[float] = None, 
                           max_val: Optional[float] = None) -> Optional[float]:
        """
        Clean numeric fields with validation
        
        Args:
            value: Raw numeric value
            min_val: Minimum allowed value
            max_val: Maximum allowed value
            
        Returns:
            Cleaned numeric value or None
        """
        if pd.isna(value) or value == '':
            return None
        
        try:
            # Convert to float
            num_value = float(str(value).replace(',', '').replace('$', '').strip())
            
            # Validate range
            if min_val is not None and num_value < min_val:
                logger.warning(f"Value {num_value} below minimum {min_val}")
                return None
            
            if max_val is not None and num_value > max_val:
                logger.warning(f"Value {num_value} above maximum {max_val}")
                return None
            
            return num_value
            
        except (ValueError, TypeError) as e:
            logger.warning(f"Could not parse numeric value '{value}': {e}")
            return None
    
    def clean_startup_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean startup funding dataset
        
        Args:
            df: Raw startup funding DataFrame
            
        Returns:
            Cleaned DataFrame
        """
        logger.info(f"Starting data cleaning for {len(df)} records")
        
        # Make a copy to avoid SettingWithCopyWarning
        df_clean = df.copy()
        
        # Common column mappings (adjust based on actual dataset)
        column_mappings = {
            'company_name': 'name',
            'startup_name': 'name',
            'organization_name': 'name',
            'funding_stage': 'deal_stage',
            'round_type': 'deal_stage',
            'investment_stage': 'deal_stage',
            'funding_amount': 'raised_amount_usd',
            'amount': 'raised_amount_usd',
            'investment_amount': 'raised_amount_usd',
            'date': 'announced_date',
            'funding_date': 'announced_date',
            'investment_date': 'announced_date'
        }
        
        # Apply column mappings
        df_clean = df_clean.rename(columns=column_mappings)
        
        # Clean each column
        for col in df_clean.columns:
            if col == 'deal_stage':
                df_clean[col] = df_clean[col].apply(self.standardize_deal_stage)
            elif col in ['raised_amount_usd', 'valuation_usd']:
                if df_clean[col].dtype == 'object':
                    # Handle currency amounts
                    df_clean[f'{col}_clean'], df_clean[f'{col}_currency'] = zip(
                        *df_clean[col].apply(self.clean_currency_amount)
                    )
                    df_clean[col] = df_clean[f'{col}_clean']
                else:
                    df_clean[col] = df_clean[col].apply(
                        lambda x: self.clean_numeric_field(x, 1000, 10_000_000_000)
                    )
            elif 'date' in col.lower():
                df_clean[col] = df_clean[col].apply(self.clean_date)
            elif df_clean[col].dtype == 'object':
                df_clean[col] = df_clean[col].apply(self.clean_text_field)
            else:
                df_clean[col] = df_clean[col].apply(
                    lambda x: self.clean_numeric_field(x)
                )
        
        # Remove completely empty rows
        df_clean = df_clean.dropna(how='all')
        
        # Log cleaning results
        original_count = len(df)
        cleaned_count = len(df_clean)
        logger.info(f"Data cleaning completed: {cleaned_count}/{original_count} records retained")
        
        return df_clean
    
    def validate_data_quality(self, df: pd.DataFrame) -> Dict[str, any]:
        """
        Validate data quality and generate report
        
        Args:
            df: DataFrame to validate
            
        Returns:
            Data quality report
        """
        report = {
            'total_records': len(df),
            'columns': list(df.columns),
            'missing_values': {},
            'data_types': {},
            'duplicate_rows': df.duplicated().sum(),
            'validation_issues': []
        }
        
        # Check missing values
        for col in df.columns:
            missing_count = df[col].isna().sum()
            missing_percentage = (missing_count / len(df)) * 100
            report['missing_values'][col] = {
                'count': missing_count,
                'percentage': missing_percentage
            }
            
            if missing_percentage > 50:
                report['validation_issues'].append(
                    f"Column '{col}' has {missing_percentage:.1f}% missing values"
                )
        
        # Check data types
        for col in df.columns:
            report['data_types'][col] = str(df[col].dtype)
        
        # Check for duplicates in key columns
        key_columns = ['name', 'deal_stage', 'announced_date']
        existing_key_columns = [col for col in key_columns if col in df.columns]
        
        if existing_key_columns:
            duplicates = df.duplicated(subset=existing_key_columns).sum()
            if duplicates > 0:
                report['validation_issues'].append(
                    f"Found {duplicates} duplicate records based on key columns"
                )
        
        return report
