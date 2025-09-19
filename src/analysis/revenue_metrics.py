"""
Revenue Metrics Module

This module provides calculations for key business metrics
used in Spotify revenue analysis, including MRR, ARPU, and churn rate.
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional, List
from dataclasses import dataclass
import logging

# Configure logging
logger = logging.getLogger(__name__)


@dataclass
class RevenueMetrics:
    """Container for calculated revenue metrics."""
    mrr: float  # Monthly Recurring Revenue
    arr: float  # Annual Recurring Revenue
    arpu: float  # Average Revenue Per User
    arpu_premium: float  # ARPU for premium users
    arpu_free: float  # ARPU for free/ad-supported users
    churn_rate: float  # Monthly churn rate percentage
    conversion_rate: float  # Free to premium conversion rate
    ltv: float  # Customer Lifetime Value
    revenue_per_plan: Dict[str, float]  # Revenue breakdown by plan
    revenue_per_region: Dict[str, float]  # Revenue breakdown by region


class RevenueCalculator:
    """
    Calculator for revenue and subscription metrics.
    
    Provides methods for calculating key business metrics used
    in subscription-based business analysis.
    """
    
    def __init__(self, avg_customer_lifespan_months: int = 36):
        """
        Initialize the RevenueCalculator.
        
        Args:
            avg_customer_lifespan_months: Average customer lifespan for LTV calculation.
        """
        self.avg_customer_lifespan_months = avg_customer_lifespan_months
        logger.info("RevenueCalculator initialized")
    
    def calculate_mrr(self, df: pd.DataFrame) -> float:
        """
        Calculate Monthly Recurring Revenue.
        
        MRR is the predictable, recurring revenue from subscriptions
        normalized to a monthly amount.
        
        Args:
            df: DataFrame with subscription data (should be for one month).
        
        Returns:
            Total MRR in USD.
        """
        if 'revenue_usd' not in df.columns:
            raise ValueError("DataFrame must contain 'revenue_usd' column")
        
        mrr = df['revenue_usd'].sum()
        logger.info(f"Calculated MRR: ${mrr:,.2f}")
        return mrr
    
    def calculate_arr(self, mrr: float) -> float:
        """
        Calculate Annual Recurring Revenue.
        
        ARR is the yearly value of recurring revenue,
        calculated as MRR * 12.
        
        Args:
            mrr: Monthly Recurring Revenue.
        
        Returns:
            Annual Recurring Revenue in USD.
        """
        arr = mrr * 12
        logger.info(f"Calculated ARR: ${arr:,.2f}")
        return arr
    
    def calculate_arpu(
        self,
        total_revenue: float,
        total_users: int,
        user_type: str = 'all'
    ) -> float:
        """
        Calculate Average Revenue Per User.
        
        ARPU measures the average revenue generated per user,
        useful for understanding unit economics.
        
        Args:
            total_revenue: Total revenue for the period.
            total_users: Total number of users.
            user_type: Type of users for logging purposes.
        
        Returns:
            ARPU in USD.
        """
        if total_users == 0:
            logger.warning("Cannot calculate ARPU with zero users")
            return 0.0
        
        arpu = total_revenue / total_users
        logger.info(f"Calculated ARPU ({user_type}): ${arpu:.2f}")
        return arpu
    
    def calculate_churn_rate(
        self,
        churned_subscribers: int,
        total_subscribers_start: int
    ) -> float:
        """
        Calculate monthly churn rate.
        
        Churn rate is the percentage of subscribers who cancel
        their subscription during a given period.
        
        Args:
            churned_subscribers: Number of subscribers who cancelled.
            total_subscribers_start: Total subscribers at period start.
        
        Returns:
            Churn rate as a percentage (0-100).
        """
        if total_subscribers_start == 0:
            logger.warning("Cannot calculate churn with zero starting subscribers")
            return 0.0
        
        churn_rate = (churned_subscribers / total_subscribers_start) * 100
        logger.info(f"Calculated churn rate: {churn_rate:.2f}%")
        return churn_rate
    
    def calculate_retention_rate(self, churn_rate: float) -> float:
        """
        Calculate retention rate from churn rate.
        
        Retention rate is the percentage of subscribers who
        remain subscribed over a given period.
        
        Args:
            churn_rate: Churn rate as a percentage.
        
        Returns:
            Retention rate as a percentage (0-100).
        """
        retention_rate = 100 - churn_rate
        logger.info(f"Calculated retention rate: {retention_rate:.2f}%")
        return retention_rate
    
    def calculate_conversion_rate(
        self,
        new_premium: int,
        total_free_users: int
    ) -> float:
        """
        Calculate free-to-premium conversion rate.
        
        Measures the percentage of free tier users who
        convert to premium subscriptions.
        
        Args:
            new_premium: Number of new premium subscribers.
            total_free_users: Total free tier users.
        
        Returns:
            Conversion rate as a percentage (0-100).
        """
        if total_free_users == 0:
            logger.warning("Cannot calculate conversion with zero free users")
            return 0.0
        
        conversion_rate = (new_premium / total_free_users) * 100
        logger.info(f"Calculated conversion rate: {conversion_rate:.2f}%")
        return conversion_rate
    
    def calculate_ltv(self, arpu: float, churn_rate: float) -> float:
        """
        Calculate Customer Lifetime Value.
        
        LTV estimates the total revenue a customer will generate
        over their entire relationship with the company.
        
        Uses the formula: LTV = ARPU × Average Customer Lifespan
        Or alternatively: LTV = ARPU / Monthly Churn Rate
        
        Args:
            arpu: Average Revenue Per User (monthly).
            churn_rate: Monthly churn rate as a decimal (not percentage).
        
        Returns:
            Estimated LTV in USD.
        """
        # Convert percentage to decimal if needed
        if churn_rate > 1:
            churn_rate = churn_rate / 100
        
        if churn_rate > 0:
            ltv = arpu / churn_rate
        else:
            # Use lifespan-based calculation if churn is zero
            ltv = arpu * self.avg_customer_lifespan_months
        
        logger.info(f"Calculated LTV: ${ltv:.2f}")
        return ltv
    
    def calculate_revenue_by_plan(
        self,
        df: pd.DataFrame,
        plan_column: str = 'plan_type',
        revenue_column: str = 'revenue_usd'
    ) -> Dict[str, float]:
        """
        Calculate revenue breakdown by subscription plan type.
        
        Args:
            df: DataFrame with subscription data.
            plan_column: Column name for plan type.
            revenue_column: Column name for revenue.
        
        Returns:
            Dictionary mapping plan types to revenue.
        """
        revenue_by_plan = df.groupby(plan_column)[revenue_column].sum().to_dict()
        
        logger.info(f"Revenue by plan: {revenue_by_plan}")
        return revenue_by_plan
    
    def calculate_revenue_by_region(
        self,
        df: pd.DataFrame,
        region_column: str = 'region',
        revenue_column: str = 'revenue_usd'
    ) -> Dict[str, float]:
        """
        Calculate revenue breakdown by geographic region.
        
        Args:
            df: DataFrame with subscription data.
            region_column: Column name for region.
            revenue_column: Column name for revenue.
        
        Returns:
            Dictionary mapping regions to revenue.
        """
        revenue_by_region = df.groupby(region_column)[revenue_column].sum().to_dict()
        
        logger.info(f"Revenue by region: {revenue_by_region}")
        return revenue_by_region
    
    def calculate_all_metrics(
        self,
        subscriptions_df: pd.DataFrame,
        regional_df: pd.DataFrame,
        period_start: Optional[str] = None,
        period_end: Optional[str] = None
    ) -> RevenueMetrics:
        """
        Calculate all revenue metrics for a given period.
        
        Args:
            subscriptions_df: Subscription revenue data.
            regional_df: Regional market data.
            period_start: Start date for the period (optional).
            period_end: End date for the period (optional).
        
        Returns:
            RevenueMetrics dataclass with all calculated metrics.
        """
        # Filter by period if specified
        if period_start:
            subscriptions_df = subscriptions_df[
                subscriptions_df['date'] >= period_start
            ]
            regional_df = regional_df[regional_df['date'] >= period_start]
        
        if period_end:
            subscriptions_df = subscriptions_df[
                subscriptions_df['date'] <= period_end
            ]
            regional_df = regional_df[regional_df['date'] <= period_end]
        
        # Calculate MRR (using latest month's data)
        latest_date = subscriptions_df['date'].max()
        latest_month_data = subscriptions_df[subscriptions_df['date'] == latest_date]
        mrr = self.calculate_mrr(latest_month_data)
        arr = self.calculate_arr(mrr)
        
        # Get user counts from regional data
        latest_regional = regional_df[regional_df['date'] == latest_date]
        total_users = latest_regional['total_users'].sum()
        premium_users = latest_regional['premium_users'].sum()
        free_users = latest_regional['free_users'].sum()
        
        # Calculate ARPU metrics
        arpu = self.calculate_arpu(mrr, total_users, 'all')
        arpu_premium = self.calculate_arpu(mrr, premium_users, 'premium')
        
        # Calculate ad revenue for free users
        ad_revenue_estimate = mrr * 0.12  # Approximate ad revenue ratio
        arpu_free = self.calculate_arpu(ad_revenue_estimate, free_users, 'free')
        
        # Calculate churn rate
        total_churned = latest_month_data['churned_subscribers'].sum()
        previous_date = latest_date - pd.DateOffset(months=1)
        previous_month_data = subscriptions_df[
            subscriptions_df['date'] == previous_date
        ]
        
        if len(previous_month_data) > 0:
            previous_subscribers = previous_month_data['subscribers'].sum()
        else:
            previous_subscribers = latest_month_data['subscribers'].sum()
        
        churn_rate = self.calculate_churn_rate(total_churned, previous_subscribers)
        
        # Calculate conversion rate
        new_subscribers = latest_month_data['new_subscribers'].sum()
        conversion_rate = self.calculate_conversion_rate(new_subscribers, free_users)
        
        # Calculate LTV
        ltv = self.calculate_ltv(arpu_premium, churn_rate)
        
        # Calculate revenue breakdowns
        revenue_by_plan = self.calculate_revenue_by_plan(subscriptions_df)
        revenue_by_region = self.calculate_revenue_by_region(subscriptions_df)
        
        metrics = RevenueMetrics(
            mrr=mrr,
            arr=arr,
            arpu=arpu,
            arpu_premium=arpu_premium,
            arpu_free=arpu_free,
            churn_rate=churn_rate,
            conversion_rate=conversion_rate,
            ltv=ltv,
            revenue_per_plan=revenue_by_plan,
            revenue_per_region=revenue_by_region
        )
        
        logger.info("Calculated all revenue metrics")
        return metrics


def get_metrics_summary(metrics: RevenueMetrics) -> Dict[str, str]:
    """
    Generate a formatted summary of revenue metrics.
    
    Args:
        metrics: RevenueMetrics dataclass.
    
    Returns:
        Dictionary with formatted metric strings.
    """
    summary = {
        'Monthly Recurring Revenue': f"${metrics.mrr:,.2f}",
        'Annual Recurring Revenue': f"${metrics.arr:,.2f}",
        'ARPU (All Users)': f"${metrics.arpu:.2f}",
        'ARPU (Premium)': f"${metrics.arpu_premium:.2f}",
        'ARPU (Free/Ad-Supported)': f"${metrics.arpu_free:.2f}",
        'Monthly Churn Rate': f"{metrics.churn_rate:.2f}%",
        'Conversion Rate': f"{metrics.conversion_rate:.2f}%",
        'Customer Lifetime Value': f"${metrics.ltv:,.2f}"
    }
    
    return summary
