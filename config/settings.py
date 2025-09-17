"""
Spotify Revenue Analysis - Configuration Settings

This module contains all configuration parameters for the project,
including file paths, analysis parameters, and dashboard settings.
"""

import os
from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent

# Data directories
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

# Data file paths
SUBSCRIPTIONS_FILE = RAW_DATA_DIR / "subscriptions.csv"
AD_REVENUE_FILE = RAW_DATA_DIR / "ad_revenue.csv"
REGIONAL_DATA_FILE = RAW_DATA_DIR / "regional_data.csv"

# Analysis parameters
ANALYSIS_START_DATE = "2023-01-01"
ANALYSIS_END_DATE = "2024-12-31"

# Subscription plan types
SUBSCRIPTION_PLANS = [
    "Individual",
    "Family",
    "Student",
    "Duo"
]

# Geographic regions for analysis
REGIONS = [
    "North America",
    "Europe",
    "Latin America",
    "Asia Pacific",
    "Rest of World"
]

# Dashboard configuration
DASHBOARD_HOST = "127.0.0.1"
DASHBOARD_PORT = 8050
DASHBOARD_DEBUG = True

# Chart color palette (Spotify-inspired)
COLOR_PALETTE = {
    "primary": "#1DB954",      # Spotify Green
    "secondary": "#191414",    # Spotify Black
    "accent": "#1ED760",       # Bright Green
    "background": "#121212",   # Dark Background
    "text": "#FFFFFF",         # White Text
    "muted": "#B3B3B3",        # Gray Text
    "individual": "#1DB954",
    "family": "#1ED760",
    "student": "#169C46",
    "duo": "#14833B"
}

# Currency formatting
CURRENCY_SYMBOL = "$"
CURRENCY_DECIMAL_PLACES = 2

# Date formatting
DATE_FORMAT = "%Y-%m-%d"
DISPLAY_DATE_FORMAT = "%B %d, %Y"
