# 🎵 Spotify Revenue Analysis & Insights Dashboard

A comprehensive data analysis and visualization project demonstrating skills in data modeling, business intelligence, and dashboard storytelling for Spotify's revenue strategy.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Pandas](https://img.shields.io/badge/Pandas-2.0%2B-green)
![Dash](https://img.shields.io/badge/Dash-2.11%2B-purple)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 📋 Overview

This project simulates a revenue analysis dashboard that helps Spotify's internal strategy team gain insights into:

- **Subscription Revenue** - Premium Individual, Family, Student, and Duo plans
- **Advertising Revenue** - Ad-supported tier monetization
- **Regional Performance** - Geographic market analysis
- **Growth Metrics** - MRR, ARPU, Churn Rate, LTV, and more

## 🏗️ Project Structure

```
spotify-revenue-analysis/
├── README.md                     # Project documentation
├── requirements.txt              # Python dependencies
├── config/
│   └── settings.py               # Configuration settings
├── data/
│   ├── raw/                      # Raw data files
│   │   ├── subscriptions.csv     # Subscription revenue data
│   │   ├── ad_revenue.csv        # Advertising revenue data
│   │   └── regional_data.csv     # Regional market data
│   └── processed/                # Cleaned/transformed data
├── src/
│   ├── data/
│   │   ├── loader.py             # Data loading utilities
│   │   └── processor.py          # Data transformation
│   ├── analysis/
│   │   ├── revenue_metrics.py    # Revenue calculations
│   │   ├── subscription_analysis.py
│   │   └── trend_analyzer.py     # Time-series analysis
│   └── visualization/
│       ├── charts.py             # Chart components
│       └── dashboard.py          # Interactive dashboard
├── notebooks/
│   └── exploratory_analysis.ipynb
└── tests/
    └── test_revenue_metrics.py
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- pip package manager

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/spotify-revenue-analysis.git
   cd spotify-revenue-analysis
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

### Running the Dashboard

```bash
python -m src.visualization.dashboard
```

The dashboard will be available at `http://127.0.0.1:8050`

### Running Tests

```bash
pytest tests/ -v
```

## 📊 Key Features

### Business Metrics
- **Monthly Recurring Revenue (MRR)** - Track monthly subscription income
- **Average Revenue Per User (ARPU)** - Understand user value
- **Churn Rate** - Monitor customer retention
- **Customer Lifetime Value (LTV)** - Predict long-term revenue

### Interactive Dashboard
- Real-time filtering by region, plan type, and date range
- Drill-down analysis from region to plan level
- Trend visualization with forecasting
- KPI cards with period-over-period comparisons

### Analysis Capabilities
- Time-series trend detection
- Seasonality analysis
- Anomaly detection
- Year-over-year growth comparison

## 📈 Data Model

### Subscription Data
| Column | Description |
|--------|-------------|
| date | Record date |
| plan_type | Individual, Family, Student, Duo |
| region | Geographic region |
| subscribers | Total subscriber count |
| revenue_usd | Revenue in USD |
| new_subscribers | New signups |
| churned_subscribers | Cancellations |
| price_usd | Subscription price |

### Advertising Data
| Column | Description |
|--------|-------------|
| date | Record date |
| region | Geographic region |
| impressions | Ad impressions served |
| clicks | Ad clicks |
| cpm_usd | Cost per mille |
| revenue_usd | Total ad revenue |

### Regional Data
| Column | Description |
|--------|-------------|
| date | Record date |
| region | Geographic region |
| total_users | All platform users |
| premium_users | Paid subscribers |
| free_users | Ad-supported users |
| market_share_pct | Regional market share |

## 🔧 Configuration

Edit `config/settings.py` to customize:

```python
# Dashboard settings
DASHBOARD_HOST = "127.0.0.1"
DASHBOARD_PORT = 8050
DASHBOARD_DEBUG = True

# Analysis parameters
ANALYSIS_START_DATE = "2023-01-01"
ANALYSIS_END_DATE = "2024-12-31"
```

## 🎨 Visualization Theme

The dashboard uses a Spotify-inspired dark theme with the following color palette:

| Color | Hex | Usage |
|-------|-----|-------|
| Spotify Green | `#1DB954` | Primary accent |
| Black | `#191414` | Navigation |
| Dark Background | `#121212` | Main background |
| Surface | `#282828` | Card backgrounds |
| Gray | `#B3B3B3` | Muted text |

## 🧪 Testing

The project includes comprehensive unit tests for core functionality:

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_revenue_metrics.py -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html
```

## 📁 Sample Data

The project includes 24 months of simulated data (2023-2024) covering:
- 5 geographic regions
- 4 subscription plan types
- Monthly subscription and ad revenue metrics
- User growth and churn data

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👤 Author

**Wisnu**
- Email: wisnujati29@gmail.com

---

*This is a portfolio project for demonstration purposes. All data is simulated and does not represent actual Spotify metrics.*
