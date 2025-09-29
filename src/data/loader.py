"""
Data Loader Module

This module provides utilities for loading and validating
raw data files for the Spotify Revenue Analysis project.
"""

import pandas as pd
from pathlib import Path
from typing import Optional, Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataLoader:
    """
    A class to handle loading and validation of revenue data files.
    
    This loader supports CSV files and provides basic validation
    to ensure data integrity before analysis.
    """
    
    def __init__(self, data_dir: Optional[Path] = None):
        """
        Initialize the DataLoader with a data directory.
        
        Args:
            data_dir: Path to the data directory. If None, uses default.
        """
        if data_dir is None:
            # Default to project's data directory
            self.data_dir = Path(__file__).parent.parent.parent / "data" / "raw"
        else:
            self.data_dir = Path(data_dir)
        
        logger.info(f"DataLoader initialized with data directory: {self.data_dir}")
    
    def load_subscriptions(self) -> pd.DataFrame:
        """
        Load the subscription revenue dataset.
        
        Returns:
            DataFrame containing subscription revenue data with columns:
            - date: Date of the record
            - plan_type: Type of subscription plan
            - region: Geographic region
            - subscribers: Number of subscribers
            - revenue_usd: Revenue in USD
            - new_subscribers: New subscribers added
            - churned_subscribers: Subscribers who cancelled
            - price_usd: Price per subscription in USD
        
        Raises:
            FileNotFoundError: If the subscription file doesn't exist.
            ValueError: If required columns are missing.
        """
        file_path = self.data_dir / "subscriptions.csv"
        df = self._load_csv(file_path)
        
        # Validate required columns
        required_columns = [
            'date', 'plan_type', 'region', 'subscribers',
            'revenue_usd', 'new_subscribers', 'churned_subscribers', 'price_usd'
        ]
        self._validate_columns(df, required_columns, "subscriptions")
        
        # Convert date column
        df['date'] = pd.to_datetime(df['date'])
        
        logger.info(f"Loaded {len(df)} subscription records")
        return df
    
    def load_ad_revenue(self) -> pd.DataFrame:
        """
        Load the advertising revenue dataset.
        
        Returns:
            DataFrame containing ad revenue data with columns:
            - date: Date of the record
            - region: Geographic region
            - impressions: Number of ad impressions
            - clicks: Number of ad clicks
            - ctr: Click-through rate
            - cpm_usd: Cost per mille in USD
            - revenue_usd: Total ad revenue in USD
            - unique_listeners: Number of unique ad-supported listeners
            - avg_session_minutes: Average listening session length
        
        Raises:
            FileNotFoundError: If the ad revenue file doesn't exist.
            ValueError: If required columns are missing.
        """
        file_path = self.data_dir / "ad_revenue.csv"
        df = self._load_csv(file_path)
        
        # Validate required columns
        required_columns = [
            'date', 'region', 'impressions', 'clicks', 'ctr',
            'cpm_usd', 'revenue_usd', 'unique_listeners', 'avg_session_minutes'
        ]
        self._validate_columns(df, required_columns, "ad_revenue")
        
        # Convert date column
        df['date'] = pd.to_datetime(df['date'])
        
        logger.info(f"Loaded {len(df)} ad revenue records")
        return df
    
    def load_regional_data(self) -> pd.DataFrame:
        """
        Load the regional market data.
        
        Returns:
            DataFrame containing regional data with columns:
            - date: Date of the record
            - region: Geographic region
            - total_users: Total number of users
            - premium_users: Number of premium subscribers
            - free_users: Number of free tier users
            - market_share_pct: Market share percentage
            - yoy_growth_pct: Year-over-year growth percentage
            - avg_listening_hours: Average listening hours per user
            - top_genre: Most popular genre in the region
            - currency_code: Local currency code
            - exchange_rate_to_usd: Exchange rate to USD
        
        Raises:
            FileNotFoundError: If the regional data file doesn't exist.
            ValueError: If required columns are missing.
        """
        file_path = self.data_dir / "regional_data.csv"
        df = self._load_csv(file_path)
        
        # Validate required columns
        required_columns = [
            'date', 'region', 'total_users', 'premium_users', 'free_users',
            'market_share_pct', 'yoy_growth_pct', 'avg_listening_hours',
            'top_genre', 'currency_code', 'exchange_rate_to_usd'
        ]
        self._validate_columns(df, required_columns, "regional_data")
        
        # Convert date column
        df['date'] = pd.to_datetime(df['date'])
        
        logger.info(f"Loaded {len(df)} regional data records")
        return df
    
    def load_all_data(self) -> Dict[str, pd.DataFrame]:
        """
        Load all available datasets.
        
        Returns:
            Dictionary containing all loaded DataFrames:
            - 'subscriptions': Subscription revenue data
            - 'ad_revenue': Advertising revenue data
            - 'regional': Regional market data
        """
        data = {
            'subscriptions': self.load_subscriptions(),
            'ad_revenue': self.load_ad_revenue(),
            'regional': self.load_regional_data()
        }
        
        logger.info("All datasets loaded successfully")
        return data
    
    def _load_csv(self, file_path: Path) -> pd.DataFrame:
        """
        Load a CSV file with comprehensive error handling.
        
        Args:
            file_path: Path to the CSV file.
        
        Returns:
            Loaded DataFrame.
        
        Raises:
            FileNotFoundError: If the file doesn't exist.
            ValueError: If the file cannot be parsed.
            PermissionError: If the file cannot be read.
        """
        if not file_path.exists():
            logger.error(f"Data file not found: {file_path}")
            raise FileNotFoundError(f"Data file not found: {file_path}")
        
        try:
            logger.info(f"Loading data from: {file_path}")
            df = pd.read_csv(file_path)
            
            # Validate DataFrame is not empty
            if df.empty:
                logger.warning(f"Loaded empty DataFrame from: {file_path}")
            
            return df
            
        except pd.errors.EmptyDataError as e:
            logger.error(f"Empty or corrupt CSV file: {file_path}")
            raise ValueError(f"Empty or corrupt CSV file: {file_path}") from e
            
        except pd.errors.ParserError as e:
            logger.error(f"Failed to parse CSV file: {file_path}")
            raise ValueError(f"Failed to parse CSV file: {file_path}") from e
            
        except PermissionError as e:
            logger.error(f"Permission denied reading file: {file_path}")
            raise
        
        except Exception as e:
            logger.error(f"Unexpected error loading {file_path}: {e}")
            raise
    
    def _validate_columns(
        self,
        df: pd.DataFrame,
        required_columns: list,
        dataset_name: str
    ) -> None:
        """
        Validate that all required columns are present in the DataFrame.
        
        Args:
            df: DataFrame to validate.
            required_columns: List of required column names.
            dataset_name: Name of the dataset for error messages.
        
        Raises:
            ValueError: If any required columns are missing.
        """
        missing_columns = set(required_columns) - set(df.columns)
        
        if missing_columns:
            raise ValueError(
                f"Missing required columns in {dataset_name}: {missing_columns}"
            )


def get_data_summary(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Generate a summary of a DataFrame.
    
    Args:
        df: DataFrame to summarize.
    
    Returns:
        Dictionary containing summary statistics.
    """
    summary = {
        'row_count': len(df),
        'column_count': len(df.columns),
        'columns': list(df.columns),
        'dtypes': df.dtypes.to_dict(),
        'memory_usage_mb': df.memory_usage(deep=True).sum() / (1024 * 1024),
        'null_counts': df.isnull().sum().to_dict()
    }
    
    return summary
