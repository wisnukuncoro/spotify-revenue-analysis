"""
Charts Module

This module provides chart components for the Spotify Revenue
Dashboard using Plotly for interactive visualizations.
"""

import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from typing import List, Dict, Optional
import logging

# Configure logging
logger = logging.getLogger(__name__)

# Spotify-inspired color palette
SPOTIFY_COLORS = {
    'primary': '#1DB954',      # Spotify Green
    'secondary': '#191414',    # Spotify Black
    'accent': '#1ED760',       # Bright Green
    'background': '#121212',   # Dark Background
    'surface': '#282828',      # Card Background
    'text': '#FFFFFF',         # White Text
    'muted': '#B3B3B3',        # Gray Text
    'individual': '#1DB954',
    'family': '#1ED760',
    'student': '#169C46',
    'duo': '#14833B'
}

# Regional colors
REGION_COLORS = {
    'North America': '#1DB954',
    'Europe': '#1ED760',
    'Latin America': '#169C46',
    'Asia Pacific': '#14833B',
    'Rest of World': '#0D5C2E'
}


def create_layout_template() -> go.layout.Template:
    """
    Create a custom Plotly template with Spotify-inspired styling.
    
    Returns:
        Plotly template object.
    """
    template = go.layout.Template()
    
    template.layout = go.Layout(
        paper_bgcolor=SPOTIFY_COLORS['background'],
        plot_bgcolor=SPOTIFY_COLORS['surface'],
        font=dict(
            family="Circular, Helvetica, Arial, sans-serif",
            color=SPOTIFY_COLORS['text'],
            size=12
        ),
        title=dict(
            font=dict(size=20, color=SPOTIFY_COLORS['text']),
            x=0.5,
            xanchor='center'
        ),
        xaxis=dict(
            gridcolor='rgba(255,255,255,0.1)',
            zerolinecolor='rgba(255,255,255,0.1)'
        ),
        yaxis=dict(
            gridcolor='rgba(255,255,255,0.1)',
            zerolinecolor='rgba(255,255,255,0.1)'
        ),
        legend=dict(
            bgcolor='rgba(0,0,0,0)',
            font=dict(color=SPOTIFY_COLORS['text'])
        ),
        colorway=[
            SPOTIFY_COLORS['primary'],
            SPOTIFY_COLORS['accent'],
            SPOTIFY_COLORS['student'],
            SPOTIFY_COLORS['duo'],
            '#FF6B6B',
            '#4ECDC4'
        ]
    )
    
    return template


class ChartFactory:
    """
    Factory class for creating various chart types.
    
    Provides methods to create consistent, styled charts
    for the revenue dashboard.
    """
    
    def __init__(self):
        """Initialize the ChartFactory with Spotify template."""
        self.template = create_layout_template()
        logger.info("ChartFactory initialized with Spotify template")
    
    def create_revenue_trend_chart(
        self,
        df: pd.DataFrame,
        date_column: str = 'date',
        value_column: str = 'revenue_usd',
        title: str = 'Revenue Trend'
    ) -> go.Figure:
        """
        Create a line chart showing revenue trend over time.
        
        Args:
            df: DataFrame with time-series data.
            date_column: Column name for dates.
            value_column: Column name for values.
            title: Chart title.
        
        Returns:
            Plotly Figure object.
        """
        fig = go.Figure()
        
        # Handle empty DataFrame
        if df is None or df.empty:
            fig.add_annotation(
                text="No data available",
                xref="paper", yref="paper",
                x=0.5, y=0.5,
                showarrow=False,
                font=dict(size=16, color=SPOTIFY_COLORS['muted'])
            )
            fig.update_layout(
                template=self.template,
                title=title,
                xaxis=dict(visible=False),
                yaxis=dict(visible=False)
            )
            logger.warning(f"Empty data for chart: {title}")
            return fig
        
        # Validate columns exist
        if date_column not in df.columns or value_column not in df.columns:
            logger.error(f"Required columns missing: {date_column}, {value_column}")
            return fig
        
        # Add main trend line
        fig.add_trace(go.Scatter(
            x=df[date_column],
            y=df[value_column],
            mode='lines+markers',
            name='Revenue',
            line=dict(color=SPOTIFY_COLORS['primary'], width=3),
            marker=dict(size=8),
            hovertemplate='<b>%{x}</b><br>Revenue: $%{y:,.0f}<extra></extra>'
        ))
        
        # Add filled area under line
        fig.add_trace(go.Scatter(
            x=df[date_column],
            y=df[value_column],
            fill='tozeroy',
            mode='none',
            fillcolor='rgba(29, 185, 84, 0.2)',
            showlegend=False,
            hoverinfo='skip'
        ))
        
        fig.update_layout(
            template=self.template,
            title=title,
            xaxis_title='Date',
            yaxis_title='Revenue (USD)',
            yaxis_tickformat='$,.0f',
            hovermode='x unified'
        )
        
        logger.info(f"Created revenue trend chart: {title}")
        return fig
    
    def create_revenue_by_plan_chart(
        self,
        df: pd.DataFrame,
        plan_column: str = 'plan_type',
        revenue_column: str = 'revenue_usd'
    ) -> go.Figure:
        """
        Create a pie/donut chart showing revenue breakdown by plan.
        
        Args:
            df: DataFrame with plan data.
            plan_column: Column name for plan types.
            revenue_column: Column name for revenue.
        
        Returns:
            Plotly Figure object.
        """
        # Aggregate by plan
        plan_revenue = df.groupby(plan_column)[revenue_column].sum().reset_index()
        
        # Map colors
        colors = [SPOTIFY_COLORS.get(p.lower(), SPOTIFY_COLORS['primary']) 
                  for p in plan_revenue[plan_column]]
        
        fig = go.Figure(data=[go.Pie(
            labels=plan_revenue[plan_column],
            values=plan_revenue[revenue_column],
            hole=0.6,
            marker=dict(colors=colors, line=dict(color='#121212', width=2)),
            textinfo='percent+label',
            textposition='outside',
            hovertemplate='<b>%{label}</b><br>Revenue: $%{value:,.0f}<br>Share: %{percent}<extra></extra>'
        )])
        
        fig.update_layout(
            template=self.template,
            title='Revenue by Subscription Plan',
            showlegend=True,
            legend=dict(orientation='h', yanchor='bottom', y=-0.2)
        )
        
        logger.info("Created revenue by plan chart")
        return fig
    
    def create_regional_comparison_chart(
        self,
        df: pd.DataFrame,
        region_column: str = 'region',
        value_column: str = 'revenue_usd',
        title: str = 'Revenue by Region'
    ) -> go.Figure:
        """
        Create a bar chart comparing metrics across regions.
        
        Args:
            df: DataFrame with regional data.
            region_column: Column name for regions.
            value_column: Column name for values.
            title: Chart title.
        
        Returns:
            Plotly Figure object.
        """
        # Aggregate by region
        regional = df.groupby(region_column)[value_column].sum().reset_index()
        regional = regional.sort_values(value_column, ascending=True)
        
        colors = [REGION_COLORS.get(r, SPOTIFY_COLORS['primary']) 
                  for r in regional[region_column]]
        
        fig = go.Figure(go.Bar(
            x=regional[value_column],
            y=regional[region_column],
            orientation='h',
            marker=dict(color=colors),
            text=regional[value_column].apply(lambda x: f'${x/1e6:.1f}M'),
            textposition='outside',
            hovertemplate='<b>%{y}</b><br>Revenue: $%{x:,.0f}<extra></extra>'
        ))
        
        fig.update_layout(
            template=self.template,
            title=title,
            xaxis_title='Revenue (USD)',
            yaxis_title='',
            xaxis_tickformat='$,.0f'
        )
        
        logger.info(f"Created regional comparison chart: {title}")
        return fig
    
    def create_subscriber_growth_chart(
        self,
        df: pd.DataFrame,
        date_column: str = 'date'
    ) -> go.Figure:
        """
        Create a chart showing subscriber growth with new vs churned.
        
        Args:
            df: DataFrame with subscriber data.
            date_column: Column name for dates.
        
        Returns:
            Plotly Figure object.
        """
        # Aggregate by date
        monthly = df.groupby(date_column).agg({
            'new_subscribers': 'sum',
            'churned_subscribers': 'sum',
            'subscribers': 'sum'
        }).reset_index()
        
        monthly['net_change'] = monthly['new_subscribers'] - monthly['churned_subscribers']
        
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=['Net Subscriber Change', 'Total Subscribers'],
            vertical_spacing=0.15
        )
        
        # Net change bar chart
        colors = ['#1DB954' if x >= 0 else '#FF6B6B' for x in monthly['net_change']]
        
        fig.add_trace(
            go.Bar(
                x=monthly[date_column],
                y=monthly['net_change'],
                name='Net Change',
                marker_color=colors,
                hovertemplate='<b>%{x}</b><br>Net Change: %{y:,.0f}<extra></extra>'
            ),
            row=1, col=1
        )
        
        # Total subscribers line
        fig.add_trace(
            go.Scatter(
                x=monthly[date_column],
                y=monthly['subscribers'],
                name='Total Subscribers',
                mode='lines+markers',
                line=dict(color=SPOTIFY_COLORS['primary'], width=3),
                hovertemplate='<b>%{x}</b><br>Total: %{y:,.0f}<extra></extra>'
            ),
            row=2, col=1
        )
        
        fig.update_layout(
            template=self.template,
            title='Subscriber Growth Analysis',
            showlegend=True,
            height=600
        )
        
        logger.info("Created subscriber growth chart")
        return fig
    
    def create_kpi_cards(
        self,
        metrics: Dict[str, any],
        previous_metrics: Optional[Dict[str, any]] = None
    ) -> go.Figure:
        """
        Create a figure with KPI indicator cards with trend deltas.
        
        Args:
            metrics: Dictionary of metric names and values.
            previous_metrics: Optional dictionary of previous period metrics for delta calculation.
        
        Returns:
            Plotly Figure object.
        """
        num_metrics = len(metrics)
        
        fig = make_subplots(
            rows=1, cols=num_metrics,
            specs=[[{'type': 'indicator'}] * num_metrics]
        )
        
        for i, (name, value) in enumerate(metrics.items(), 1):
            # Calculate delta if previous metrics provided
            delta_value = None
            delta_ref = None
            if previous_metrics and name in previous_metrics:
                delta_ref = previous_metrics[name]
                if isinstance(value, (int, float)) and isinstance(delta_ref, (int, float)):
                    delta_value = value - delta_ref
            
            # Configure indicator mode
            mode = "number+delta" if delta_value is not None else "number"
            
            indicator_config = {
                'mode': mode,
                'value': value if isinstance(value, (int, float)) else 0,
                'title': {'text': name, 'font': {'size': 14}},
                'number': {'font': {'size': 28, 'color': SPOTIFY_COLORS['primary']}}
            }
            
            if delta_value is not None:
                indicator_config['delta'] = {
                    'reference': delta_ref,
                    'valueformat': '.1%' if abs(delta_ref) > 0 and abs(delta_value/delta_ref) < 1 else ',.0f',
                    'increasing': {'color': SPOTIFY_COLORS['primary']},
                    'decreasing': {'color': '#FF6B6B'}
                }
            
            fig.add_trace(
                go.Indicator(**indicator_config),
                row=1, col=i
            )
        
        fig.update_layout(
            template=self.template,
            height=150,
            margin=dict(t=50, b=20, l=20, r=20)
        )
        
        logger.info(f"Created KPI cards for {num_metrics} metrics")
        return fig
    
    def create_heatmap(
        self,
        df: pd.DataFrame,
        x_column: str,
        y_column: str,
        value_column: str,
        title: str = 'Metric Heatmap'
    ) -> go.Figure:
        """
        Create a heatmap visualization.
        
        Args:
            df: DataFrame with data.
            x_column: Column for x-axis.
            y_column: Column for y-axis.
            value_column: Column for cell values.
            title: Chart title.
        
        Returns:
            Plotly Figure object.
        """
        # Pivot data for heatmap
        pivot = df.pivot_table(
            index=y_column,
            columns=x_column,
            values=value_column,
            aggfunc='sum'
        )
        
        fig = go.Figure(data=go.Heatmap(
            z=pivot.values,
            x=pivot.columns,
            y=pivot.index,
            colorscale=[
                [0, SPOTIFY_COLORS['secondary']],
                [0.5, SPOTIFY_COLORS['student']],
                [1, SPOTIFY_COLORS['primary']]
            ],
            hovertemplate='%{x}<br>%{y}<br>Value: %{z:,.0f}<extra></extra>'
        ))
        
        fig.update_layout(
            template=self.template,
            title=title,
            xaxis_title=x_column.replace('_', ' ').title(),
            yaxis_title=y_column.replace('_', ' ').title()
        )
        
        logger.info(f"Created heatmap: {title}")
        return fig


def create_drill_down_chart(
    df: pd.DataFrame,
    primary_column: str,
    secondary_column: str,
    value_column: str,
    title: str = 'Drill-Down Analysis'
) -> go.Figure:
    """
    Create a sunburst chart for hierarchical drill-down analysis.
    
    Args:
        df: DataFrame with hierarchical data.
        primary_column: Primary grouping column.
        secondary_column: Secondary grouping column.
        value_column: Column containing values.
        title: Chart title.
    
    Returns:
        Plotly Figure object.
    """
    # Aggregate data
    grouped = df.groupby([primary_column, secondary_column])[value_column].sum().reset_index()
    
    fig = px.sunburst(
        grouped,
        path=[primary_column, secondary_column],
        values=value_column,
        color=value_column,
        color_continuous_scale=[
            SPOTIFY_COLORS['secondary'],
            SPOTIFY_COLORS['student'],
            SPOTIFY_COLORS['primary']
        ],
        title=title
    )
    
    fig.update_layout(
        paper_bgcolor=SPOTIFY_COLORS['background'],
        plot_bgcolor=SPOTIFY_COLORS['surface'],
        font=dict(color=SPOTIFY_COLORS['text'])
    )
    
    logger.info(f"Created drill-down chart: {title}")
    return fig


def apply_chart_filters(
    fig: go.Figure,
    show_legend: bool = True,
    show_grid: bool = True,
    enable_zoom: bool = True
) -> go.Figure:
    """
    Apply common filter and display options to a chart.
    
    Args:
        fig: Plotly Figure to modify.
        show_legend: Whether to show legend.
        show_grid: Whether to show grid lines.
        enable_zoom: Whether to enable zoom functionality.
    
    Returns:
        Modified Plotly Figure.
    """
    fig.update_layout(
        showlegend=show_legend,
        xaxis=dict(
            showgrid=show_grid,
            gridcolor='rgba(255,255,255,0.1)' if show_grid else None
        ),
        yaxis=dict(
            showgrid=show_grid,
            gridcolor='rgba(255,255,255,0.1)' if show_grid else None
        ),
        dragmode='zoom' if enable_zoom else 'pan'
    )
    
    return fig


def save_chart(fig: go.Figure, filename: str, format: str = 'html') -> None:
    """
    Save a chart to file.
    
    Args:
        fig: Plotly Figure object.
        filename: Output filename (without extension).
        format: Output format ('html' or 'png').
    """
    if format == 'html':
        fig.write_html(f"{filename}.html")
    elif format == 'png':
        fig.write_image(f"{filename}.png", scale=2)
    
    logger.info(f"Saved chart to {filename}.{format}")
