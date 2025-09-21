"""
Trend Analyzer Module

This module provides time-series analysis and trend detection
capabilities for revenue and subscription data.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import logging

# Configure logging
logger = logging.getLogger(__name__)


class TrendDirection(Enum):
    """Enumeration for trend direction."""
    INCREASING = "increasing"
    DECREASING = "decreasing"
    STABLE = "stable"


@dataclass
class TrendResult:
    """Container for trend analysis results."""
    metric_name: str
    direction: TrendDirection
    slope: float
    correlation: float
    percent_change: float
    start_value: float
    end_value: float
    forecast_next: float


@dataclass
class SeasonalityResult:
    """Container for seasonality analysis results."""
    metric_name: str
    has_seasonality: bool
    peak_month: Optional[int]
    trough_month: Optional[int]
    seasonal_amplitude: float
    monthly_indices: Dict[int, float]


class TrendAnalyzer:
    """
    Analyzer for time-series trends and seasonality.
    
    Provides methods for detecting trends, calculating growth rates,
    and identifying seasonal patterns in revenue data.
    """
    
    def __init__(self, significance_threshold: float = 0.1):
        """
        Initialize the TrendAnalyzer.
        
        Args:
            significance_threshold: Threshold for considering a trend significant.
        """
        self.significance_threshold = significance_threshold
        logger.info("TrendAnalyzer initialized")
    
    def detect_trend(
        self,
        df: pd.DataFrame,
        value_column: str,
        date_column: str = 'date'
    ) -> TrendResult:
        """
        Detect the trend direction for a given metric.
        
        Uses linear regression to determine trend direction and strength.
        
        Args:
            df: DataFrame with time-series data.
            value_column: Column name containing values to analyze.
            date_column: Column name for dates.
        
        Returns:
            TrendResult with trend analysis details.
        """
        df = df.copy()
        df = df.sort_values(date_column)
        
        values = df[value_column].values
        n = len(values)
        x = np.arange(n)
        
        # Calculate linear regression coefficients
        mean_x = np.mean(x)
        mean_y = np.mean(values)
        
        numerator = np.sum((x - mean_x) * (values - mean_y))
        denominator = np.sum((x - mean_x) ** 2)
        
        slope = numerator / denominator if denominator != 0 else 0
        intercept = mean_y - slope * mean_x
        
        # Calculate correlation coefficient (R-value)
        predicted = intercept + slope * x
        ss_res = np.sum((values - predicted) ** 2)
        ss_tot = np.sum((values - mean_y) ** 2)
        r_squared = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0
        correlation = np.sqrt(abs(r_squared)) * np.sign(slope)
        
        # Determine trend direction
        relative_slope = slope / mean_y if mean_y != 0 else 0
        
        if abs(relative_slope) < self.significance_threshold:
            direction = TrendDirection.STABLE
        elif slope > 0:
            direction = TrendDirection.INCREASING
        else:
            direction = TrendDirection.DECREASING
        
        # Calculate percent change
        start_value = values[0]
        end_value = values[-1]
        percent_change = ((end_value - start_value) / start_value * 100) if start_value != 0 else 0
        
        # Forecast next value
        forecast_next = intercept + slope * n
        
        result = TrendResult(
            metric_name=value_column,
            direction=direction,
            slope=slope,
            correlation=correlation,
            percent_change=percent_change,
            start_value=start_value,
            end_value=end_value,
            forecast_next=forecast_next
        )
        
        logger.info(f"Detected {direction.value} trend for {value_column}")
        return result
    
    def calculate_moving_average(
        self,
        df: pd.DataFrame,
        value_column: str,
        window: int = 3,
        date_column: str = 'date'
    ) -> pd.DataFrame:
        """
        Calculate moving average for smoothing time-series data.
        
        Args:
            df: DataFrame with time-series data.
            value_column: Column name containing values.
            window: Window size for moving average.
            date_column: Column name for dates.
        
        Returns:
            DataFrame with moving average column added.
        """
        df = df.copy()
        df = df.sort_values(date_column)
        
        ma_column = f'{value_column}_ma{window}'
        df[ma_column] = df[value_column].rolling(window=window, min_periods=1).mean()
        
        logger.info(f"Calculated {window}-period moving average for {value_column}")
        return df
    
    def detect_seasonality(
        self,
        df: pd.DataFrame,
        value_column: str,
        date_column: str = 'date'
    ) -> SeasonalityResult:
        """
        Detect seasonal patterns in the data.
        
        Analyzes monthly patterns to identify peak and trough periods.
        
        Args:
            df: DataFrame with at least 12 months of data.
            value_column: Column name containing values.
            date_column: Column name for dates.
        
        Returns:
            SeasonalityResult with seasonality analysis.
        """
        df = df.copy()
        df[date_column] = pd.to_datetime(df[date_column])
        df['month'] = df[date_column].dt.month
        
        # Calculate monthly averages
        monthly_avg = df.groupby('month')[value_column].mean()
        overall_avg = df[value_column].mean()
        
        # Calculate seasonal indices
        seasonal_indices = (monthly_avg / overall_avg).to_dict()
        
        # Determine peak and trough
        peak_month = monthly_avg.idxmax()
        trough_month = monthly_avg.idxmin()
        
        # Calculate amplitude
        amplitude = (monthly_avg.max() - monthly_avg.min()) / overall_avg
        
        # Check if seasonality is significant
        has_seasonality = amplitude > 0.1  # 10% variation threshold
        
        result = SeasonalityResult(
            metric_name=value_column,
            has_seasonality=has_seasonality,
            peak_month=peak_month if has_seasonality else None,
            trough_month=trough_month if has_seasonality else None,
            seasonal_amplitude=amplitude,
            monthly_indices=seasonal_indices
        )
        
        logger.info(f"Seasonality {'detected' if has_seasonality else 'not detected'} for {value_column}")
        return result
    
    def calculate_yoy_growth(
        self,
        df: pd.DataFrame,
        value_column: str,
        date_column: str = 'date'
    ) -> pd.DataFrame:
        """
        Calculate year-over-year growth rates.
        
        Args:
            df: DataFrame with time-series data spanning multiple years.
            value_column: Column name containing values.
            date_column: Column name for dates.
        
        Returns:
            DataFrame with YoY growth column added.
        """
        df = df.copy()
        df = df.sort_values(date_column)
        df[date_column] = pd.to_datetime(df[date_column])
        
        # Create year and month columns
        df['year'] = df[date_column].dt.year
        df['month'] = df[date_column].dt.month
        
        # Calculate YoY growth
        yoy_column = f'{value_column}_yoy_growth'
        
        # Merge with previous year data
        prev_year = df.copy()
        prev_year['year'] = prev_year['year'] + 1
        prev_year = prev_year[['year', 'month', value_column]].rename(
            columns={value_column: 'prev_year_value'}
        )
        
        df = df.merge(prev_year, on=['year', 'month'], how='left')
        
        df[yoy_column] = (
            (df[value_column] - df['prev_year_value']) / df['prev_year_value'] * 100
        )
        
        # Clean up
        df = df.drop(columns=['prev_year_value'])
        
        logger.info(f"Calculated YoY growth for {value_column}")
        return df
    
    def identify_anomalies(
        self,
        df: pd.DataFrame,
        value_column: str,
        threshold: float = 2.0
    ) -> pd.DataFrame:
        """
        Identify anomalous values in the time series.
        
        Uses z-score method to detect outliers.
        
        Args:
            df: DataFrame with time-series data.
            value_column: Column name containing values.
            threshold: Z-score threshold for anomaly detection.
        
        Returns:
            DataFrame with anomaly flag column.
        """
        df = df.copy()
        
        mean = df[value_column].mean()
        std = df[value_column].std()
        
        df['z_score'] = (df[value_column] - mean) / std if std != 0 else 0
        df['is_anomaly'] = abs(df['z_score']) > threshold
        
        anomaly_count = df['is_anomaly'].sum()
        logger.info(f"Identified {anomaly_count} anomalies in {value_column}")
        
        return df
    
    def compare_periods(
        self,
        df: pd.DataFrame,
        value_column: str,
        period1_start: str,
        period1_end: str,
        period2_start: str,
        period2_end: str,
        date_column: str = 'date'
    ) -> Dict[str, float]:
        """
        Compare metrics between two time periods.
        
        Args:
            df: DataFrame with time-series data.
            value_column: Column name containing values.
            period1_start: Start date of first period.
            period1_end: End date of first period.
            period2_start: Start date of second period.
            period2_end: End date of second period.
            date_column: Column name for dates.
        
        Returns:
            Dictionary with comparison metrics.
        """
        df = df.copy()
        df[date_column] = pd.to_datetime(df[date_column])
        
        period1 = df[(df[date_column] >= period1_start) & (df[date_column] <= period1_end)]
        period2 = df[(df[date_column] >= period2_start) & (df[date_column] <= period2_end)]
        
        period1_sum = period1[value_column].sum()
        period2_sum = period2[value_column].sum()
        period1_avg = period1[value_column].mean()
        period2_avg = period2[value_column].mean()
        
        comparison = {
            'period1_total': period1_sum,
            'period2_total': period2_sum,
            'period1_average': period1_avg,
            'period2_average': period2_avg,
            'total_change': period2_sum - period1_sum,
            'total_change_pct': ((period2_sum - period1_sum) / period1_sum * 100) if period1_sum != 0 else 0,
            'avg_change': period2_avg - period1_avg,
            'avg_change_pct': ((period2_avg - period1_avg) / period1_avg * 100) if period1_avg != 0 else 0
        }
        
        logger.info(f"Compared {value_column} between periods")
        return comparison


def generate_trend_report(
    df: pd.DataFrame,
    metrics: List[str],
    date_column: str = 'date'
) -> Dict[str, Dict]:
    """
    Generate a comprehensive trend report for multiple metrics.
    
    Args:
        df: DataFrame with time-series data.
        metrics: List of column names to analyze.
        date_column: Column name for dates.
    
    Returns:
        Dictionary containing trend analysis for each metric.
    """
    analyzer = TrendAnalyzer()
    report = {}
    
    for metric in metrics:
        if metric not in df.columns:
            continue
        
        trend = analyzer.detect_trend(df, metric, date_column)
        seasonality = analyzer.detect_seasonality(df, metric, date_column)
        
        report[metric] = {
            'trend_direction': trend.direction.value,
            'percent_change': f"{trend.percent_change:.2f}%",
            'correlation': f"{trend.correlation:.3f}",
            'has_seasonality': seasonality.has_seasonality,
            'peak_month': seasonality.peak_month,
            'seasonal_amplitude': f"{seasonality.seasonal_amplitude:.2%}"
        }
    
    return report
