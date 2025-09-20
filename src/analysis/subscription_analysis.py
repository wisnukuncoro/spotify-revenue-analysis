"""
Subscription Analysis Module

This module provides analysis functions specifically for
subscription-related metrics and insights.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import logging

# Configure logging
logger = logging.getLogger(__name__)


@dataclass
class PlanPerformance:
    """Container for subscription plan performance metrics."""
    plan_type: str
    total_subscribers: int
    total_revenue: float
    average_price: float
    subscriber_share: float  # Percentage of total subscribers
    revenue_share: float  # Percentage of total revenue
    growth_rate: float  # Month-over-month growth
    churn_rate: float


@dataclass
class CohortMetrics:
    """Container for cohort analysis metrics."""
    cohort_date: str
    initial_size: int
    current_size: int
    retention_rate: float
    average_ltv: float


class SubscriptionAnalyzer:
    """
    Analyzer for subscription-specific metrics and insights.
    
    Provides detailed analysis of subscription plans, cohorts,
    and user behavior patterns.
    """
    
    def __init__(self):
        """Initialize the SubscriptionAnalyzer."""
        logger.info("SubscriptionAnalyzer initialized")
    
    def analyze_plan_performance(
        self,
        df: pd.DataFrame,
        period: Optional[str] = None
    ) -> List[PlanPerformance]:
        """
        Analyze performance metrics for each subscription plan.
        
        Args:
            df: DataFrame with subscription data.
            period: Optional date string to filter to specific month.
        
        Returns:
            List of PlanPerformance objects for each plan type.
        """
        if period:
            df = df[df['date'] == period]
        
        # Get the latest data if no period specified
        if not period:
            latest_date = df['date'].max()
            df = df[df['date'] == latest_date]
        
        # Calculate totals
        total_subscribers = df['subscribers'].sum()
        total_revenue = df['revenue_usd'].sum()
        
        # Group by plan type
        plan_metrics = df.groupby('plan_type').agg({
            'subscribers': 'sum',
            'revenue_usd': 'sum',
            'price_usd': 'mean',
            'churned_subscribers': 'sum'
        }).reset_index()
        
        results = []
        for _, row in plan_metrics.iterrows():
            subscriber_share = (row['subscribers'] / total_subscribers * 100) if total_subscribers > 0 else 0
            revenue_share = (row['revenue_usd'] / total_revenue * 100) if total_revenue > 0 else 0
            churn_rate = (row['churned_subscribers'] / row['subscribers'] * 100) if row['subscribers'] > 0 else 0
            
            performance = PlanPerformance(
                plan_type=row['plan_type'],
                total_subscribers=int(row['subscribers']),
                total_revenue=row['revenue_usd'],
                average_price=row['price_usd'],
                subscriber_share=subscriber_share,
                revenue_share=revenue_share,
                growth_rate=0.0,  # Will be calculated separately
                churn_rate=churn_rate
            )
            results.append(performance)
        
        logger.info(f"Analyzed performance for {len(results)} plan types")
        return results
    
    def calculate_plan_growth(
        self,
        df: pd.DataFrame,
        plan_type: str
    ) -> pd.DataFrame:
        """
        Calculate month-over-month growth for a specific plan.
        
        Args:
            df: DataFrame with subscription data.
            plan_type: The subscription plan type to analyze.
        
        Returns:
            DataFrame with monthly growth rates.
        """
        plan_data = df[df['plan_type'] == plan_type].copy()
        
        # Aggregate by date
        monthly = plan_data.groupby('date').agg({
            'subscribers': 'sum',
            'revenue_usd': 'sum'
        }).reset_index()
        
        monthly = monthly.sort_values('date')
        
        # Calculate growth rates
        monthly['subscriber_growth'] = monthly['subscribers'].pct_change() * 100
        monthly['revenue_growth'] = monthly['revenue_usd'].pct_change() * 100
        
        logger.info(f"Calculated growth metrics for {plan_type} plan")
        return monthly
    
    def analyze_regional_distribution(
        self,
        df: pd.DataFrame,
        period: Optional[str] = None
    ) -> Dict[str, Dict[str, float]]:
        """
        Analyze subscription distribution across regions.
        
        Args:
            df: DataFrame with subscription data.
            period: Optional date string to filter to specific month.
        
        Returns:
            Nested dictionary with region -> metrics mapping.
        """
        if period:
            df = df[df['date'] == period]
        else:
            latest_date = df['date'].max()
            df = df[df['date'] == latest_date]
        
        total_subscribers = df['subscribers'].sum()
        total_revenue = df['revenue_usd'].sum()
        
        regional = df.groupby('region').agg({
            'subscribers': 'sum',
            'revenue_usd': 'sum',
            'price_usd': 'mean'
        }).reset_index()
        
        results = {}
        for _, row in regional.iterrows():
            results[row['region']] = {
                'subscribers': int(row['subscribers']),
                'revenue': row['revenue_usd'],
                'arpu': row['revenue_usd'] / row['subscribers'] if row['subscribers'] > 0 else 0,
                'subscriber_share': row['subscribers'] / total_subscribers * 100 if total_subscribers > 0 else 0,
                'revenue_share': row['revenue_usd'] / total_revenue * 100 if total_revenue > 0 else 0
            }
        
        logger.info(f"Analyzed distribution across {len(results)} regions")
        return results
    
    def calculate_net_subscriber_change(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Calculate net subscriber changes over time.
        
        Args:
            df: DataFrame with subscription data.
        
        Returns:
            DataFrame with net change metrics.
        """
        # Aggregate by date
        monthly = df.groupby('date').agg({
            'new_subscribers': 'sum',
            'churned_subscribers': 'sum',
            'subscribers': 'sum'
        }).reset_index()
        
        monthly = monthly.sort_values('date')
        monthly['net_change'] = monthly['new_subscribers'] - monthly['churned_subscribers']
        monthly['churn_rate'] = monthly['churned_subscribers'] / monthly['subscribers'] * 100
        
        logger.info("Calculated net subscriber changes")
        return monthly
    
    def identify_high_value_segments(
        self,
        df: pd.DataFrame,
        top_n: int = 5
    ) -> pd.DataFrame:
        """
        Identify highest value subscriber segments.
        
        Args:
            df: DataFrame with subscription data.
            top_n: Number of top segments to return.
        
        Returns:
            DataFrame with top segments by revenue.
        """
        latest_date = df['date'].max()
        latest_data = df[df['date'] == latest_date]
        
        # Create segment key
        latest_data = latest_data.copy()
        latest_data['segment'] = latest_data['plan_type'] + ' - ' + latest_data['region']
        
        # Calculate segment metrics
        segments = latest_data.groupby('segment').agg({
            'subscribers': 'sum',
            'revenue_usd': 'sum'
        }).reset_index()
        
        segments['arpu'] = segments['revenue_usd'] / segments['subscribers']
        segments = segments.sort_values('revenue_usd', ascending=False)
        
        logger.info(f"Identified top {top_n} high-value segments")
        return segments.head(top_n)
    
    def forecast_subscribers(
        self,
        df: pd.DataFrame,
        months_ahead: int = 6,
        method: str = 'linear'
    ) -> pd.DataFrame:
        """
        Forecast future subscriber counts.
        
        Args:
            df: DataFrame with historical subscription data.
            months_ahead: Number of months to forecast.
            method: Forecasting method ('linear' or 'growth_rate').
        
        Returns:
            DataFrame with forecasted values.
        """
        # Aggregate by date
        monthly = df.groupby('date').agg({
            'subscribers': 'sum'
        }).reset_index()
        
        monthly = monthly.sort_values('date')
        
        if method == 'linear':
            # Simple linear trend
            monthly['month_num'] = range(len(monthly))
            
            # Calculate linear coefficients
            x = monthly['month_num'].values
            y = monthly['subscribers'].values
            
            n = len(x)
            slope = (n * np.sum(x * y) - np.sum(x) * np.sum(y)) / (n * np.sum(x**2) - np.sum(x)**2)
            intercept = (np.sum(y) - slope * np.sum(x)) / n
            
            # Generate forecast
            last_month_num = monthly['month_num'].max()
            last_date = monthly['date'].max()
            
            forecast_data = []
            for i in range(1, months_ahead + 1):
                forecast_date = last_date + pd.DateOffset(months=i)
                forecast_subscribers = intercept + slope * (last_month_num + i)
                forecast_data.append({
                    'date': forecast_date,
                    'subscribers': int(forecast_subscribers),
                    'type': 'forecast'
                })
            
            forecast_df = pd.DataFrame(forecast_data)
        
        else:  # growth_rate method
            # Use average growth rate
            monthly['growth'] = monthly['subscribers'].pct_change()
            avg_growth = monthly['growth'].mean()
            
            last_date = monthly['date'].max()
            last_subscribers = monthly['subscribers'].iloc[-1]
            
            forecast_data = []
            current_subscribers = last_subscribers
            
            for i in range(1, months_ahead + 1):
                forecast_date = last_date + pd.DateOffset(months=i)
                current_subscribers = current_subscribers * (1 + avg_growth)
                forecast_data.append({
                    'date': forecast_date,
                    'subscribers': int(current_subscribers),
                    'type': 'forecast'
                })
            
            forecast_df = pd.DataFrame(forecast_data)
        
        logger.info(f"Generated {months_ahead}-month subscriber forecast using {method} method")
        return forecast_df


def get_subscription_insights(
    subscriptions_df: pd.DataFrame
) -> Dict[str, any]:
    """
    Generate comprehensive subscription insights.
    
    Args:
        subscriptions_df: DataFrame with subscription data.
    
    Returns:
        Dictionary containing various insights.
    """
    analyzer = SubscriptionAnalyzer()
    
    # Get latest date
    latest_date = subscriptions_df['date'].max()
    
    insights = {
        'analysis_date': str(latest_date),
        'plan_performance': [
            {
                'plan': p.plan_type,
                'subscribers': p.total_subscribers,
                'revenue': p.total_revenue,
                'subscriber_share': f"{p.subscriber_share:.1f}%",
                'revenue_share': f"{p.revenue_share:.1f}%"
            }
            for p in analyzer.analyze_plan_performance(subscriptions_df)
        ],
        'regional_distribution': analyzer.analyze_regional_distribution(subscriptions_df),
        'net_changes': analyzer.calculate_net_subscriber_change(subscriptions_df).to_dict('records')[-3:],
        'top_segments': analyzer.identify_high_value_segments(subscriptions_df).to_dict('records')
    }
    
    return insights
