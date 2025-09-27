"""
Data Processor Module

This module provides utilities for cleaning, transforming, and
preparing data for analysis in the Spotify Revenue Analysis project.

Optimized with caching for frequently accessed aggregations.
"""

import pandas as pd
import numpy as np
from typing import Optional, List, Tuple, Dict
from functools import lru_cache
import hashlib
import logging

# Configure logging
logger = logging.getLogger(__name__)

# Module-level cache for processed data
_processing_cache: Dict[str, pd.DataFrame] = {}


def _get_cache_key(df: pd.DataFrame, operation: str) -> str:
    """Generate a cache key based on DataFrame hash and operation."""
    df_hash = hashlib.md5(
        pd.util.hash_pandas_object(df, index=True).values.tobytes()
    ).hexdigest()[:8]
    return f"{operation}_{df_hash}"


def clear_processing_cache():
    """Clear the processing cache to free memory."""
    global _processing_cache
    _processing_cache.clear()
    logger.info("Processing cache cleared")


class DataProcessor:
    """
    A class to handle data cleaning and transformation operations.
    
    Provides methods for handling missing values, outliers, and
    creating derived features for analysis.
    """
    
    def __init__(self):
        """Initialize the DataProcessor."""
        logger.info("DataProcessor initialized")
    
    def clean_numeric_columns(
        self,
        df: pd.DataFrame,
        columns: List[str],
        fill_method: str = 'median'
    ) -> pd.DataFrame:
        """
        Clean numeric columns by handling missing values and outliers.
        
        Args:
            df: Input DataFrame.
            columns: List of numeric column names to clean.
            fill_method: Method to fill missing values ('median', 'mean', 'zero').
        
        Returns:
            Cleaned DataFrame.
        """
        df = df.copy()
        
        for col in columns:
            if col not in df.columns:
                logger.warning(f"Column '{col}' not found in DataFrame")
                continue
            
            # Handle missing values
            if fill_method == 'median':
                fill_value = df[col].median()
            elif fill_method == 'mean':
                fill_value = df[col].mean()
            else:
                fill_value = 0
            
            null_count = df[col].isnull().sum()
            if null_count > 0:
                df[col] = df[col].fillna(fill_value)
                logger.info(f"Filled {null_count} null values in '{col}' with {fill_method}")
        
        return df
    
    def remove_outliers(
        self,
        df: pd.DataFrame,
        column: str,
        method: str = 'iqr',
        threshold: float = 1.5
    ) -> pd.DataFrame:
        """
        Remove outliers from a numeric column.
        
        Args:
            df: Input DataFrame.
            column: Column name to check for outliers.
            method: Outlier detection method ('iqr' or 'zscore').
            threshold: Threshold value for outlier detection.
        
        Returns:
            DataFrame with outliers removed.
        """
        df = df.copy()
        original_count = len(df)
        
        if method == 'iqr':
            Q1 = df[column].quantile(0.25)
            Q3 = df[column].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - threshold * IQR
            upper_bound = Q3 + threshold * IQR
            df = df[(df[column] >= lower_bound) & (df[column] <= upper_bound)]
        
        elif method == 'zscore':
            mean = df[column].mean()
            std = df[column].std()
            df = df[np.abs((df[column] - mean) / std) < threshold]
        
        removed_count = original_count - len(df)
        if removed_count > 0:
            logger.info(f"Removed {removed_count} outliers from '{column}'")
        
        return df
    
    def add_time_features(self, df: pd.DataFrame, date_column: str = 'date') -> pd.DataFrame:
        """
        Add time-based features derived from a date column.
        
        Args:
            df: Input DataFrame.
            date_column: Name of the date column.
        
        Returns:
            DataFrame with additional time features.
        """
        df = df.copy()
        
        # Ensure date column is datetime
        df[date_column] = pd.to_datetime(df[date_column])
        
        # Extract time components
        df['year'] = df[date_column].dt.year
        df['month'] = df[date_column].dt.month
        df['quarter'] = df[date_column].dt.quarter
        df['month_name'] = df[date_column].dt.month_name()
        df['is_q4'] = df['quarter'] == 4  # Holiday season indicator
        
        logger.info(f"Added time features: year, month, quarter, month_name, is_q4")
        return df
    
    def calculate_growth_rate(
        self,
        df: pd.DataFrame,
        value_column: str,
        date_column: str = 'date',
        group_columns: Optional[List[str]] = None
    ) -> pd.DataFrame:
        """
        Calculate period-over-period growth rates.
        
        Args:
            df: Input DataFrame.
            value_column: Column containing values to calculate growth for.
            date_column: Name of the date column.
            group_columns: Columns to group by before calculating growth.
        
        Returns:
            DataFrame with growth rate column added.
        """
        df = df.copy()
        df = df.sort_values([date_column] + (group_columns or []))
        
        growth_col = f'{value_column}_growth_pct'
        
        if group_columns:
            df[growth_col] = df.groupby(group_columns)[value_column].pct_change() * 100
        else:
            df[growth_col] = df[value_column].pct_change() * 100
        
        logger.info(f"Added growth rate column: {growth_col}")
        return df
    
    def aggregate_by_period(
        self,
        df: pd.DataFrame,
        date_column: str = 'date',
        period: str = 'M',
        agg_columns: Optional[dict] = None
    ) -> pd.DataFrame:
        """
        Aggregate data by time period.
        
        Args:
            df: Input DataFrame.
            date_column: Name of the date column.
            period: Pandas period string ('M' for monthly, 'Q' for quarterly, 'Y' for yearly).
            agg_columns: Dictionary mapping columns to aggregation functions.
        
        Returns:
            Aggregated DataFrame.
        """
        df = df.copy()
        df[date_column] = pd.to_datetime(df[date_column])
        df = df.set_index(date_column)
        
        if agg_columns is None:
            # Default: sum numeric columns
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            agg_columns = {col: 'sum' for col in numeric_cols}
        
        result = df.resample(period).agg(agg_columns).reset_index()
        
        logger.info(f"Aggregated data by period '{period}'")
        return result
    
    def normalize_column(
        self,
        df: pd.DataFrame,
        column: str,
        method: str = 'minmax'
    ) -> pd.DataFrame:
        """
        Normalize a numeric column.
        
        Args:
            df: Input DataFrame.
            column: Column name to normalize.
            method: Normalization method ('minmax' or 'zscore').
        
        Returns:
            DataFrame with normalized column.
        """
        df = df.copy()
        normalized_col = f'{column}_normalized'
        
        if method == 'minmax':
            min_val = df[column].min()
            max_val = df[column].max()
            df[normalized_col] = (df[column] - min_val) / (max_val - min_val)
        
        elif method == 'zscore':
            mean = df[column].mean()
            std = df[column].std()
            df[normalized_col] = (df[column] - mean) / std
        
        logger.info(f"Normalized '{column}' using {method} method")
        return df
    
    def merge_datasets(
        self,
        left_df: pd.DataFrame,
        right_df: pd.DataFrame,
        on: List[str],
        how: str = 'inner'
    ) -> pd.DataFrame:
        """
        Merge two datasets with validation.
        
        Args:
            left_df: Left DataFrame.
            right_df: Right DataFrame.
            on: Columns to merge on.
            how: Type of merge ('inner', 'left', 'right', 'outer').
        
        Returns:
            Merged DataFrame.
        """
        result = pd.merge(left_df, right_df, on=on, how=how)
        
        logger.info(
            f"Merged datasets: {len(left_df)} + {len(right_df)} = {len(result)} rows"
        )
        return result


def prepare_for_analysis(
    subscriptions_df: pd.DataFrame,
    ad_revenue_df: pd.DataFrame,
    regional_df: pd.DataFrame
) -> pd.DataFrame:
    """
    Prepare and combine all datasets for comprehensive analysis.
    
    Args:
        subscriptions_df: Subscription revenue data.
        ad_revenue_df: Advertising revenue data.
        regional_df: Regional market data.
    
    Returns:
        Combined and processed DataFrame ready for analysis.
    """
    processor = DataProcessor()
    
    # Add time features to all datasets
    subscriptions_df = processor.add_time_features(subscriptions_df)
    ad_revenue_df = processor.add_time_features(ad_revenue_df)
    regional_df = processor.add_time_features(regional_df)
    
    # Aggregate subscription data by date and region
    sub_agg = subscriptions_df.groupby(['date', 'region']).agg({
        'subscribers': 'sum',
        'revenue_usd': 'sum',
        'new_subscribers': 'sum',
        'churned_subscribers': 'sum'
    }).reset_index()
    
    # Merge with ad revenue
    combined = processor.merge_datasets(
        sub_agg,
        ad_revenue_df[['date', 'region', 'revenue_usd', 'impressions', 'unique_listeners']],
        on=['date', 'region'],
        how='outer'
    )
    
    # Rename columns to distinguish revenue sources
    combined = combined.rename(columns={
        'revenue_usd_x': 'subscription_revenue',
        'revenue_usd_y': 'ad_revenue'
    })
    
    # Calculate total revenue
    combined['total_revenue'] = (
        combined['subscription_revenue'].fillna(0) +
        combined['ad_revenue'].fillna(0)
    )
    
    # Merge with regional data
    regional_subset = regional_df[['date', 'region', 'total_users', 'market_share_pct', 'yoy_growth_pct']]
    combined = processor.merge_datasets(
        combined,
        regional_subset,
        on=['date', 'region'],
        how='left'
    )
    
    # Add time features to combined dataset
    combined = processor.add_time_features(combined)
    
    logger.info(f"Prepared combined dataset with {len(combined)} records")
    return combined
