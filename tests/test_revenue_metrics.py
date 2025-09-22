"""
Unit Tests for Revenue Metrics Module

This module contains comprehensive tests for the revenue metrics
calculations to ensure accuracy and reliability.
"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from analysis.revenue_metrics import (
    RevenueCalculator,
    RevenueMetrics,
    get_metrics_summary
)


class TestRevenueCalculator:
    """Test suite for RevenueCalculator class."""
    
    @pytest.fixture
    def calculator(self):
        """Create a RevenueCalculator instance for tests."""
        return RevenueCalculator(avg_customer_lifespan_months=36)
    
    @pytest.fixture
    def sample_subscription_data(self):
        """Create sample subscription data for tests."""
        data = {
            'date': pd.to_datetime(['2024-01-01'] * 4),
            'plan_type': ['Individual', 'Family', 'Student', 'Duo'],
            'region': ['North America'] * 4,
            'subscribers': [1000000, 500000, 300000, 200000],
            'revenue_usd': [9990000, 7495000, 1497000, 2600000],
            'new_subscribers': [50000, 25000, 20000, 10000],
            'churned_subscribers': [20000, 10000, 8000, 5000],
            'price_usd': [9.99, 14.99, 4.99, 13.00]
        }
        return pd.DataFrame(data)
    
    @pytest.fixture
    def sample_regional_data(self):
        """Create sample regional data for tests."""
        data = {
            'date': pd.to_datetime(['2024-01-01']),
            'region': ['North America'],
            'total_users': [5000000],
            'premium_users': [2000000],
            'free_users': [3000000],
            'market_share_pct': [35.0],
            'yoy_growth_pct': [10.0]
        }
        return pd.DataFrame(data)
    
    def test_calculate_mrr(self, calculator, sample_subscription_data):
        """Test MRR calculation."""
        mrr = calculator.calculate_mrr(sample_subscription_data)
        
        expected_mrr = 9990000 + 7495000 + 1497000 + 2600000
        assert mrr == expected_mrr
        assert mrr == 21582000
    
    def test_calculate_arr(self, calculator):
        """Test ARR calculation from MRR."""
        mrr = 21582000
        arr = calculator.calculate_arr(mrr)
        
        assert arr == mrr * 12
        assert arr == 258984000
    
    def test_calculate_arpu(self, calculator):
        """Test ARPU calculation."""
        total_revenue = 21582000
        total_users = 2000000
        
        arpu = calculator.calculate_arpu(total_revenue, total_users)
        
        expected_arpu = 21582000 / 2000000
        assert arpu == expected_arpu
        assert arpu == 10.791
    
    def test_calculate_arpu_zero_users(self, calculator):
        """Test ARPU calculation with zero users."""
        arpu = calculator.calculate_arpu(1000000, 0)
        assert arpu == 0.0
    
    def test_calculate_churn_rate(self, calculator):
        """Test churn rate calculation."""
        churned = 20000
        start_subscribers = 1000000
        
        churn_rate = calculator.calculate_churn_rate(churned, start_subscribers)
        
        expected_rate = (20000 / 1000000) * 100
        assert churn_rate == expected_rate
        assert churn_rate == 2.0
    
    def test_calculate_churn_rate_zero_subscribers(self, calculator):
        """Test churn rate with zero starting subscribers."""
        churn_rate = calculator.calculate_churn_rate(100, 0)
        assert churn_rate == 0.0
    
    def test_calculate_retention_rate(self, calculator):
        """Test retention rate calculation."""
        churn_rate = 2.5
        retention_rate = calculator.calculate_retention_rate(churn_rate)
        
        assert retention_rate == 97.5
    
    def test_calculate_conversion_rate(self, calculator):
        """Test conversion rate calculation."""
        new_premium = 50000
        total_free = 3000000
        
        conversion_rate = calculator.calculate_conversion_rate(new_premium, total_free)
        
        expected_rate = (50000 / 3000000) * 100
        assert abs(conversion_rate - expected_rate) < 0.001
    
    def test_calculate_conversion_rate_zero_free_users(self, calculator):
        """Test conversion rate with zero free users."""
        conversion_rate = calculator.calculate_conversion_rate(100, 0)
        assert conversion_rate == 0.0
    
    def test_calculate_ltv(self, calculator):
        """Test LTV calculation."""
        arpu = 10.791
        churn_rate = 2.0  # 2% monthly churn
        
        ltv = calculator.calculate_ltv(arpu, churn_rate)
        
        # LTV = ARPU / churn_rate (as decimal)
        expected_ltv = 10.791 / 0.02
        assert abs(ltv - expected_ltv) < 0.01
    
    def test_calculate_ltv_zero_churn(self, calculator):
        """Test LTV calculation with zero churn."""
        arpu = 10.0
        ltv = calculator.calculate_ltv(arpu, 0)
        
        # Should use lifespan-based calculation
        expected_ltv = 10.0 * 36
        assert ltv == expected_ltv
    
    def test_calculate_revenue_by_plan(self, calculator, sample_subscription_data):
        """Test revenue breakdown by plan."""
        revenue_by_plan = calculator.calculate_revenue_by_plan(sample_subscription_data)
        
        assert 'Individual' in revenue_by_plan
        assert 'Family' in revenue_by_plan
        assert 'Student' in revenue_by_plan
        assert 'Duo' in revenue_by_plan
        
        assert revenue_by_plan['Individual'] == 9990000
        assert revenue_by_plan['Family'] == 7495000
    
    def test_calculate_revenue_by_region(self, calculator, sample_subscription_data):
        """Test revenue breakdown by region."""
        revenue_by_region = calculator.calculate_revenue_by_region(sample_subscription_data)
        
        assert 'North America' in revenue_by_region
        assert revenue_by_region['North America'] == 21582000


class TestRevenueMetricsDataclass:
    """Test suite for RevenueMetrics dataclass."""
    
    def test_revenue_metrics_creation(self):
        """Test creating a RevenueMetrics instance."""
        metrics = RevenueMetrics(
            mrr=21582000,
            arr=258984000,
            arpu=10.791,
            arpu_premium=10.791,
            arpu_free=0.5,
            churn_rate=2.0,
            conversion_rate=1.67,
            ltv=539.55,
            revenue_per_plan={'Individual': 9990000, 'Family': 7495000},
            revenue_per_region={'North America': 21582000}
        )
        
        assert metrics.mrr == 21582000
        assert metrics.arr == 258984000
        assert metrics.churn_rate == 2.0
    
    def test_get_metrics_summary(self):
        """Test metrics summary generation."""
        metrics = RevenueMetrics(
            mrr=21582000,
            arr=258984000,
            arpu=10.79,
            arpu_premium=10.79,
            arpu_free=0.50,
            churn_rate=2.0,
            conversion_rate=1.67,
            ltv=539.55,
            revenue_per_plan={},
            revenue_per_region={}
        )
        
        summary = get_metrics_summary(metrics)
        
        assert 'Monthly Recurring Revenue' in summary
        assert 'Annual Recurring Revenue' in summary
        assert 'Customer Lifetime Value' in summary
        assert '$21,582,000.00' in summary['Monthly Recurring Revenue']


class TestEdgeCases:
    """Test edge cases and error handling."""
    
    @pytest.fixture
    def calculator(self):
        return RevenueCalculator()
    
    def test_empty_dataframe_mrr(self, calculator):
        """Test MRR with empty DataFrame."""
        empty_df = pd.DataFrame({'revenue_usd': []})
        mrr = calculator.calculate_mrr(empty_df)
        assert mrr == 0
    
    def test_missing_column_raises_error(self, calculator):
        """Test that missing columns raise ValueError."""
        df_without_revenue = pd.DataFrame({'other_column': [1, 2, 3]})
        
        with pytest.raises(ValueError):
            calculator.calculate_mrr(df_without_revenue)
    
    def test_negative_values(self, calculator):
        """Test handling of negative values."""
        # Negative revenue shouldn't happen but should be handled
        df = pd.DataFrame({'revenue_usd': [-1000, 5000, 3000]})
        mrr = calculator.calculate_mrr(df)
        
        # Should sum even with negatives
        assert mrr == 7000
    
    def test_large_numbers(self, calculator):
        """Test handling of very large numbers."""
        large_revenue = 1e12  # 1 trillion
        large_users = 1e9  # 1 billion
        
        arpu = calculator.calculate_arpu(large_revenue, large_users)
        assert arpu == 1000.0


class TestIntegration:
    """Integration tests for revenue metrics workflow."""
    
    def test_full_metrics_calculation_workflow(self):
        """Test complete workflow of calculating all metrics."""
        calculator = RevenueCalculator()
        
        # Create realistic test data
        dates = pd.date_range('2024-01-01', periods=3, freq='MS')
        plans = ['Individual', 'Family', 'Student', 'Duo']
        regions = ['North America', 'Europe']
        
        data = []
        for date in dates:
            for plan in plans:
                for region in regions:
                    data.append({
                        'date': date,
                        'plan_type': plan,
                        'region': region,
                        'subscribers': np.random.randint(100000, 1000000),
                        'revenue_usd': np.random.randint(500000, 10000000),
                        'new_subscribers': np.random.randint(5000, 50000),
                        'churned_subscribers': np.random.randint(1000, 20000),
                        'price_usd': np.random.uniform(4.99, 14.99)
                    })
        
        df = pd.DataFrame(data)
        
        # Calculate metrics
        mrr = calculator.calculate_mrr(df[df['date'] == df['date'].max()])
        arr = calculator.calculate_arr(mrr)
        revenue_by_plan = calculator.calculate_revenue_by_plan(df)
        revenue_by_region = calculator.calculate_revenue_by_region(df)
        
        # Verify results
        assert mrr > 0
        assert arr == mrr * 12
        assert len(revenue_by_plan) == 4
        assert len(revenue_by_region) == 2
        assert sum(revenue_by_plan.values()) == df['revenue_usd'].sum()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
