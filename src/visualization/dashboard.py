"""
Dashboard Module

This module provides the main interactive dashboard for the
Spotify Revenue Analysis project using Dash.
"""

import dash
from dash import dcc, html, callback
from dash.dependencies import Input, Output, State
import dash_bootstrap_components as dbc
import pandas as pd
import logging
from pathlib import Path
import sys

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.data.loader import DataLoader
from src.data.processor import DataProcessor
from src.analysis.revenue_metrics import RevenueCalculator
from src.analysis.subscription_analysis import SubscriptionAnalyzer
from src.analysis.trend_analyzer import TrendAnalyzer
from src.visualization.charts import ChartFactory, SPOTIFY_COLORS

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Custom CSS for Spotify-inspired styling
CUSTOM_CSS = """
body {
    background-color: #121212 !important;
    color: #FFFFFF !important;
    font-family: 'Circular', 'Helvetica Neue', Helvetica, Arial, sans-serif !important;
}

.card {
    background-color: #282828 !important;
    border: none !important;
    border-radius: 8px !important;
}

.card-header {
    background-color: #282828 !important;
    border-bottom: 1px solid #404040 !important;
    color: #1DB954 !important;
    font-weight: bold !important;
}

.nav-link {
    color: #B3B3B3 !important;
}

.nav-link.active {
    color: #1DB954 !important;
    background-color: transparent !important;
    border-bottom: 2px solid #1DB954 !important;
}

.kpi-card {
    background: linear-gradient(135deg, #282828 0%, #1a1a1a 100%);
    border-radius: 12px;
    padding: 20px;
    text-align: center;
    transition: transform 0.3s ease;
}

.kpi-card:hover {
    transform: translateY(-5px);
}

.kpi-value {
    font-size: 2.5em;
    font-weight: bold;
    color: #1DB954;
}

.kpi-label {
    font-size: 0.9em;
    color: #B3B3B3;
    margin-top: 5px;
}

.filter-section {
    background-color: #282828;
    border-radius: 8px;
    padding: 15px;
    margin-bottom: 20px;
}

h1, h2, h3, h4, h5, h6 {
    color: #FFFFFF !important;
}

.dropdown .Select-control {
    background-color: #404040 !important;
    border: none !important;
    color: #FFFFFF !important;
}
"""


class SpotifyDashboard:
    """
    Main dashboard application for Spotify Revenue Analysis.
    
    Provides an interactive web interface for exploring revenue
    data, metrics, and insights.
    """
    
    def __init__(self, data_dir: Path = None):
        """
        Initialize the dashboard.
        
        Args:
            data_dir: Path to the data directory.
        """
        self.loader = DataLoader(data_dir)
        self.processor = DataProcessor()
        self.calculator = RevenueCalculator()
        self.analyzer = SubscriptionAnalyzer()
        self.trend_analyzer = TrendAnalyzer()
        self.chart_factory = ChartFactory()
        
        # Load data
        self._load_data()
        
        # Initialize Dash app
        self.app = dash.Dash(
            __name__,
            external_stylesheets=[dbc.themes.DARKLY],
            suppress_callback_exceptions=True
        )
        
        # Set up layout and callbacks
        self._setup_layout()
        self._setup_callbacks()
        
        logger.info("SpotifyDashboard initialized")
    
    def _load_data(self):
        """Load and prepare all data."""
        try:
            self.data = self.loader.load_all_data()
            self.subscriptions_df = self.data['subscriptions']
            self.ad_revenue_df = self.data['ad_revenue']
            self.regional_df = self.data['regional']
            
            # Add time features
            self.subscriptions_df = self.processor.add_time_features(
                self.subscriptions_df
            )
            
            logger.info("Data loaded successfully")
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            # Create empty DataFrames as fallback
            self.subscriptions_df = pd.DataFrame()
            self.ad_revenue_df = pd.DataFrame()
            self.regional_df = pd.DataFrame()
    
    def _create_kpi_card(self, title: str, value: str, icon: str = None) -> dbc.Card:
        """Create a KPI card component."""
        return dbc.Card([
            dbc.CardBody([
                html.Div([
                    html.Div(value, className="kpi-value"),
                    html.Div(title, className="kpi-label")
                ], className="kpi-card")
            ])
        ], className="h-100")
    
    def _create_filter_section(self) -> html.Div:
        """Create the filter section."""
        # Get unique values for filters
        regions = ['All'] + sorted(self.subscriptions_df['region'].unique().tolist()) if not self.subscriptions_df.empty else ['All']
        plans = ['All'] + sorted(self.subscriptions_df['plan_type'].unique().tolist()) if not self.subscriptions_df.empty else ['All']
        years = sorted(self.subscriptions_df['year'].unique().tolist()) if not self.subscriptions_df.empty else [2024]
        
        return html.Div([
            dbc.Row([
                dbc.Col([
                    html.Label("Region", style={'color': '#B3B3B3'}),
                    dcc.Dropdown(
                        id='region-filter',
                        options=[{'label': r, 'value': r} for r in regions],
                        value='All',
                        clearable=False,
                        style={'backgroundColor': '#404040', 'color': '#FFFFFF'}
                    )
                ], md=3),
                dbc.Col([
                    html.Label("Plan Type", style={'color': '#B3B3B3'}),
                    dcc.Dropdown(
                        id='plan-filter',
                        options=[{'label': p, 'value': p} for p in plans],
                        value='All',
                        clearable=False,
                        style={'backgroundColor': '#404040', 'color': '#FFFFFF'}
                    )
                ], md=3),
                dbc.Col([
                    html.Label("Year", style={'color': '#fff'}),
                    dcc.Dropdown(
                        id='year-filter',
                        options=[{'label': str(y), 'value': y} for y in years],
                        value=years[-1] if years else 2024,
                        clearable=False,
                        style={'backgroundColor': '#404040', 'color': '#FFFFFF'}
                    )
                ], md=3),
                dbc.Col([
                    html.Label("Date Range", style={'color': '#B3B3B3'}),
                    dcc.DatePickerRange(
                        id='date-range',
                        start_date='2024-01-01',
                        end_date='2024-12-31',
                        min_date_allowed=self.subscriptions_df['date'].min() if not self.subscriptions_df.empty else '2023-01-01',
                        max_date_allowed=self.subscriptions_df['date'].max() if not self.subscriptions_df.empty else '2024-12-31',
                        display_format='YYYY-MM-DD',
                        className='date-picker-dark'
                    )
                ], md=3)
            ])
        ], className="filter-section")
    
    def _setup_layout(self):
        """Set up the dashboard layout."""
        self.app.layout = html.Div([
            # Custom CSS injected via style tag in a Div
            html.Div(
                children=[],
                style={'display': 'none'},
                id='custom-css-container'
            ),
            
            # Header
            dbc.Navbar(
                dbc.Container([
                    dbc.NavbarBrand([
                        html.Span("🎵 ", style={'marginRight': '10px'}),
                        "Spotify Revenue Dashboard"
                    ], href="/", style={'fontWeight': 'bold', 'fontSize': '1.5em'}),
                    dbc.Tabs([
                        dbc.Tab(label="Overview", tab_id="overview", label_style={'color': '#B3B3B3'}, active_label_style={'color': '#1DB954', 'borderBottom': '2px solid #1DB954'}),
                        dbc.Tab(label="Subscriptions", tab_id="subscriptions", label_style={'color': '#B3B3B3'}, active_label_style={'color': '#1DB954', 'borderBottom': '2px solid #1DB954'}),
                        dbc.Tab(label="Trends", tab_id="trends", label_style={'color': '#B3B3B3'}, active_label_style={'color': '#1DB954', 'borderBottom': '2px solid #1DB954'}),
                        dbc.Tab(label="Regional", tab_id="regional", label_style={'color': '#B3B3B3'}, active_label_style={'color': '#1DB954', 'borderBottom': '2px solid #1DB954'})
                    ], id="nav-tabs", active_tab="overview", className="nav-tabs-custom")
                ]),
                color="#191414",
                dark=True,
                sticky="top"
            ),
            
            # Main content
            dbc.Container([
                # Page title
                html.H2(
                    "Revenue Insights & Analytics",
                    className="my-4",
                    style={'color': '#FFFFFF'}
                ),
                
                # Filters
                self._create_filter_section(),
                
                # KPI Cards Row
                html.Div(id='kpi-cards-container'),
                
                # Charts Row 1
                dbc.Row([
                    dbc.Col([
                        dbc.Card([
                            dbc.CardHeader("Revenue Trend"),
                            dbc.CardBody([
                                dcc.Graph(id='revenue-trend-chart')
                            ])
                        ])
                    ], md=8),
                    dbc.Col([
                        dbc.Card([
                            dbc.CardHeader("Revenue by Plan"),
                            dbc.CardBody([
                                dcc.Graph(id='revenue-by-plan-chart')
                            ])
                        ])
                    ], md=4)
                ], className="mb-4"),
                
                # Charts Row 2
                dbc.Row([
                    dbc.Col([
                        dbc.Card([
                            dbc.CardHeader("Subscriber Growth"),
                            dbc.CardBody([
                                dcc.Graph(id='subscriber-growth-chart')
                            ])
                        ])
                    ], md=6),
                    dbc.Col([
                        dbc.Card([
                            dbc.CardHeader("Regional Performance"),
                            dbc.CardBody([
                                dcc.Graph(id='regional-chart')
                            ])
                        ])
                    ], md=6)
                ], className="mb-4"),
                
                # Footer
                html.Footer([
                    html.Hr(style={'borderColor': '#404040'}),
                    html.P(
                        "Spotify Revenue Analysis Dashboard | Data updated as of latest available data",
                        style={'color': '#B3B3B3', 'textAlign': 'center'}
                    )
                ])
                
            ], fluid=True, style={'padding': '20px'})
        ], style={'backgroundColor': '#121212', 'minHeight': '100vh'})
    
    def _setup_callbacks(self):
        """Set up dashboard callbacks for interactivity."""
        
        @self.app.callback(
            [Output('kpi-cards-container', 'children'),
             Output('revenue-trend-chart', 'figure'),
             Output('revenue-by-plan-chart', 'figure'),
             Output('subscriber-growth-chart', 'figure'),
             Output('regional-chart', 'figure')],
            [Input('region-filter', 'value'),
             Input('plan-filter', 'value'),
             Input('year-filter', 'value'),
             Input('date-range', 'start_date'),
             Input('date-range', 'end_date')]
        )
        def update_dashboard(region, plan, year, start_date, end_date):
            """Update all dashboard components based on filters."""
            # Filter data
            df = self.subscriptions_df.copy()
            
            if region and region != 'All':
                df = df[df['region'] == region]
            if plan and plan != 'All':
                df = df[df['plan_type'] == plan]
            if year:
                df = df[df['year'] == year]
            
            # Apply date range filter
            if start_date:
                df = df[df['date'] >= pd.to_datetime(start_date)]
            if end_date:
                df = df[df['date'] <= pd.to_datetime(end_date)]
            
            # Calculate KPIs
            if not df.empty:
                latest_date = df['date'].max()
                latest_data = df[df['date'] == latest_date]
                
                mrr = latest_data['revenue_usd'].sum()
                total_subscribers = latest_data['subscribers'].sum()
                churn_rate = (latest_data['churned_subscribers'].sum() / 
                             latest_data['subscribers'].sum() * 100) if latest_data['subscribers'].sum() > 0 else 0
                new_subs = latest_data['new_subscribers'].sum()
            else:
                mrr = 0
                total_subscribers = 0
                churn_rate = 0
                new_subs = 0
            
            # Create KPI cards
            kpi_cards = dbc.Row([
                dbc.Col(self._create_kpi_card(
                    "Monthly Revenue",
                    f"${mrr/1e6:.1f}M"
                ), md=3),
                dbc.Col(self._create_kpi_card(
                    "Total Subscribers",
                    f"{total_subscribers/1e6:.1f}M"
                ), md=3),
                dbc.Col(self._create_kpi_card(
                    "Churn Rate",
                    f"{churn_rate:.2f}%"
                ), md=3),
                dbc.Col(self._create_kpi_card(
                    "New Subscribers",
                    f"{new_subs/1e3:.0f}K"
                ), md=3)
            ], className="mb-4")
            
            # Create charts
            if not df.empty:
                # Aggregate for trend chart
                trend_data = df.groupby('date').agg({
                    'revenue_usd': 'sum'
                }).reset_index()
                
                revenue_trend = self.chart_factory.create_revenue_trend_chart(
                    trend_data, title='Monthly Revenue Trend'
                )
                
                revenue_by_plan = self.chart_factory.create_revenue_by_plan_chart(df)
                subscriber_growth = self.chart_factory.create_subscriber_growth_chart(df)
                regional = self.chart_factory.create_regional_comparison_chart(
                    df, title='Revenue by Region'
                )
            else:
                # Empty charts
                revenue_trend = {}
                revenue_by_plan = {}
                subscriber_growth = {}
                regional = {}
            
            return kpi_cards, revenue_trend, revenue_by_plan, subscriber_growth, regional
    
    def run(self, host: str = '127.0.0.1', port: int = 8050, debug: bool = True):
        """
        Run the dashboard server.
        
        Args:
            host: Host address.
            port: Port number.
            debug: Enable debug mode.
        """
        logger.info(f"Starting dashboard at http://{host}:{port}")
        self.app.run_server(host=host, port=port, debug=debug)


def main():
    """Main entry point for the dashboard."""
    dashboard = SpotifyDashboard()
    # debug=False to avoid Python 3.14 compatibility issue with pkgutil.find_loader
    dashboard.run(debug=False)


if __name__ == '__main__':
    main()
