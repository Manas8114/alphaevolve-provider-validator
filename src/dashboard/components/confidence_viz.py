"""
Confidence visualization component for the Streamlit dashboard.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Any, List


class ConfidenceVisualization:
    """Confidence visualization component for validation results."""
    
    def __init__(self):
        pass
    
    def render(self):
        """Render the confidence visualization."""
        st.subheader("🎯 Confidence Score Analysis")
        
        # Generate sample confidence data
        confidence_data = self._generate_confidence_data()
        
        # Confidence distribution
        self._render_confidence_distribution(confidence_data)
        
        # Confidence trends over time
        self._render_confidence_trends(confidence_data)
        
        # Field-specific confidence
        self._render_field_confidence(confidence_data)
        
        # Confidence heatmap
        self._render_confidence_heatmap(confidence_data)
    
    def _generate_confidence_data(self) -> Dict[str, Any]:
        """Generate sample confidence data."""
        np.random.seed(42)
        
        # Generate confidence scores with realistic distribution
        n_providers = 200
        confidence_scores = np.random.beta(2, 1, n_providers)  # Skewed towards higher values
        
        # Generate time series data
        dates = pd.date_range(start='2024-01-01', periods=30, freq='D')
        daily_confidence = []
        
        for date in dates:
            daily_scores = np.random.beta(2, 1, 20)
            daily_confidence.append({
                'date': date,
                'avg_confidence': np.mean(daily_scores),
                'min_confidence': np.min(daily_scores),
                'max_confidence': np.max(daily_scores),
                'count': len(daily_scores)
            })
        
        # Field-specific confidence
        fields = ['Name', 'NPI', 'Phone', 'Email', 'Address', 'Specialty']
        field_confidence = {}
        
        for field in fields:
            if field == 'NPI':
                # NPI typically has high confidence
                field_confidence[field] = np.random.beta(3, 1, 50)
            elif field == 'Phone':
                # Phone has medium-high confidence
                field_confidence[field] = np.random.beta(2, 1, 50)
            elif field == 'Email':
                # Email has lower confidence
                field_confidence[field] = np.random.beta(1, 2, 50)
            else:
                # Other fields have medium confidence
                field_confidence[field] = np.random.beta(2, 2, 50)
        
        return {
            'confidence_scores': confidence_scores,
            'daily_confidence': daily_confidence,
            'field_confidence': field_confidence
        }
    
    def _render_confidence_distribution(self, data: Dict[str, Any]):
        """Render confidence score distribution."""
        st.subheader("📊 Confidence Score Distribution")
        
        confidence_scores = data['confidence_scores']
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Histogram
            fig = px.histogram(
                x=confidence_scores,
                nbins=20,
                title="Confidence Score Distribution",
                labels={'x': 'Confidence Score', 'y': 'Frequency'}
            )
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Box plot
            fig = px.box(
                y=confidence_scores,
                title="Confidence Score Box Plot",
                labels={'y': 'Confidence Score'}
            )
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        # Statistics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Mean", f"{np.mean(confidence_scores):.3f}")
        
        with col2:
            st.metric("Median", f"{np.median(confidence_scores):.3f}")
        
        with col3:
            st.metric("Std Dev", f"{np.std(confidence_scores):.3f}")
        
        with col4:
            st.metric("Min", f"{np.min(confidence_scores):.3f}")
    
    def _render_confidence_trends(self, data: Dict[str, Any]):
        """Render confidence trends over time."""
        st.subheader("📈 Confidence Trends Over Time")
        
        daily_data = pd.DataFrame(data['daily_confidence'])
        
        # Line chart
        fig = px.line(
            daily_data,
            x='date',
            y='avg_confidence',
            title="Average Confidence Score Over Time",
            labels={'avg_confidence': 'Average Confidence', 'date': 'Date'}
        )
        
        # Add confidence band
        fig.add_trace(go.Scatter(
            x=daily_data['date'],
            y=daily_data['max_confidence'],
            fill=None,
            mode='lines',
            line_color='rgba(0,100,80,0.2)',
            showlegend=False
        ))
        
        fig.add_trace(go.Scatter(
            x=daily_data['date'],
            y=daily_data['min_confidence'],
            fill='tonexty',
            mode='lines',
            line_color='rgba(0,100,80,0.2)',
            showlegend=False
        ))
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Trend analysis
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Calculate trend
            x = np.arange(len(daily_data))
            y = daily_data['avg_confidence']
            trend = np.polyfit(x, y, 1)[0]
            st.metric("Trend", f"{trend:+.4f}", help="Daily change in confidence")
        
        with col2:
            # Volatility
            volatility = np.std(daily_data['avg_confidence'])
            st.metric("Volatility", f"{volatility:.3f}", help="Standard deviation of daily confidence")
        
        with col3:
            # Recent performance
            recent_avg = daily_data['avg_confidence'].tail(7).mean()
            overall_avg = daily_data['avg_confidence'].mean()
            change = recent_avg - overall_avg
            st.metric("Recent vs Overall", f"{change:+.3f}", help="7-day average vs overall average")
    
    def _render_field_confidence(self, data: Dict[str, Any]):
        """Render field-specific confidence analysis."""
        st.subheader("🔍 Field-Specific Confidence Analysis")
        
        field_confidence = data['field_confidence']
        
        # Prepare data for visualization
        field_data = []
        for field, scores in field_confidence.items():
            for score in scores:
                field_data.append({'Field': field, 'Confidence': score})
        
        df = pd.DataFrame(field_data)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Box plot by field
            fig = px.box(
                df,
                x='Field',
                y='Confidence',
                title="Confidence Scores by Field",
                color='Field'
            )
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Violin plot
            fig = px.violin(
                df,
                x='Field',
                y='Confidence',
                title="Confidence Distribution by Field",
                color='Field'
            )
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        # Field statistics table
        st.subheader("📋 Field Statistics")
        
        field_stats = []
        for field, scores in field_confidence.items():
            field_stats.append({
                'Field': field,
                'Mean': f"{np.mean(scores):.3f}",
                'Median': f"{np.median(scores):.3f}",
                'Std Dev': f"{np.std(scores):.3f}",
                'Min': f"{np.min(scores):.3f}",
                'Max': f"{np.max(scores):.3f}",
                'Count': len(scores)
            })
        
        stats_df = pd.DataFrame(field_stats)
        st.dataframe(stats_df, use_container_width=True, hide_index=True)
    
    def _render_confidence_heatmap(self, data: Dict[str, Any]):
        """Render confidence heatmap."""
        st.subheader("🔥 Confidence Heatmap")
        
        # Generate heatmap data
        fields = ['Name', 'NPI', 'Phone', 'Email', 'Address', 'Specialty']
        sources = ['NPI Registry', 'CMS Directory', 'State Board', 'Web Scraping', 'Manual Entry']
        
        # Create random confidence matrix
        np.random.seed(42)
        confidence_matrix = np.random.uniform(0.3, 1.0, (len(fields), len(sources)))
        
        # Make some patterns realistic
        confidence_matrix[0, 0] = 0.95  # Name from NPI Registry
        confidence_matrix[1, 0] = 0.98  # NPI from NPI Registry
        confidence_matrix[2, 3] = 0.65  # Phone from Web Scraping
        confidence_matrix[3, 3] = 0.60  # Email from Web Scraping
        confidence_matrix[4, 2] = 0.85  # Address from State Board
        
        # Create heatmap
        fig = px.imshow(
            confidence_matrix,
            x=sources,
            y=fields,
            color_continuous_scale='RdYlGn',
            title="Confidence Scores: Fields vs Sources",
            aspect="auto"
        )
        
        fig.update_layout(
            xaxis_title="Data Sources",
            yaxis_title="Validation Fields"
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Add annotations
        st.write("**Legend:**")
        st.write("🟢 High Confidence (0.8-1.0)")
        st.write("🟡 Medium Confidence (0.6-0.8)")
        st.write("🔴 Low Confidence (0.0-0.6)")
    
    def render_confidence_breakdown(self, provider_id: str, confidence_data: Dict[str, Any]):
        """Render detailed confidence breakdown for a specific provider."""
        st.subheader(f"🔍 Confidence Breakdown: {provider_id}")
        
        # Mock confidence breakdown
        breakdown = {
            'source_reliability': 0.85,
            'data_consistency': 0.78,
            'freshness': 0.92,
            'completeness': 0.88,
            'cross_validation': 0.76,
            'overall_confidence': 0.84
        }
        
        # Create breakdown chart
        factors = list(breakdown.keys())
        scores = list(breakdown.values())
        
        fig = px.bar(
            x=factors,
            y=scores,
            title="Confidence Factor Breakdown",
            color=scores,
            color_continuous_scale='RdYlGn'
        )
        
        fig.update_layout(
            xaxis_title="Confidence Factors",
            yaxis_title="Score",
            xaxis_tickangle=-45
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Detailed breakdown table
        st.subheader("📊 Detailed Breakdown")
        
        breakdown_df = pd.DataFrame([
            {'Factor': 'Source Reliability', 'Score': 0.85, 'Weight': 0.30, 'Contribution': 0.255},
            {'Factor': 'Data Consistency', 'Score': 0.78, 'Weight': 0.25, 'Contribution': 0.195},
            {'Factor': 'Freshness', 'Score': 0.92, 'Weight': 0.20, 'Contribution': 0.184},
            {'Factor': 'Completeness', 'Score': 0.88, 'Weight': 0.15, 'Contribution': 0.132},
            {'Factor': 'Cross Validation', 'Score': 0.76, 'Weight': 0.10, 'Contribution': 0.076}
        ])
        
        st.dataframe(breakdown_df, use_container_width=True, hide_index=True)
        
        # Summary
        st.subheader("💡 Summary")
        st.write(f"**Overall Confidence:** {breakdown['overall_confidence']:.2f}")
        st.write(f"**Primary Strength:** Freshness (0.92)")
        st.write(f"**Primary Weakness:** Cross Validation (0.76)")
        st.write(f"**Recommendation:** Improve cross-validation sources for higher confidence")
    
    def render_confidence_correlation(self, data: Dict[str, Any]):
        """Render confidence correlation analysis."""
        st.subheader("🔗 Confidence Correlation Analysis")
        
        # Generate correlation data
        np.random.seed(42)
        n_samples = 100
        
        # Create correlated variables
        base_confidence = np.random.beta(2, 1, n_samples)
        
        # Variables that correlate with confidence
        validation_time = 30 - (base_confidence * 20) + np.random.normal(0, 2, n_samples)
        source_count = (base_confidence * 3) + np.random.poisson(1, n_samples)
        error_count = (1 - base_confidence) * 5 + np.random.poisson(0.5, n_samples)
        
        correlation_data = pd.DataFrame({
            'Confidence': base_confidence,
            'Validation_Time': validation_time,
            'Source_Count': source_count,
            'Error_Count': error_count
        })
        
        # Correlation matrix
        corr_matrix = correlation_data.corr()
        
        fig = px.imshow(
            corr_matrix,
            text_auto=True,
            title="Confidence Correlation Matrix",
            color_continuous_scale='RdBu',
            aspect="auto"
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Scatter plots
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.scatter(
                correlation_data,
                x='Validation_Time',
                y='Confidence',
                title="Confidence vs Validation Time",
                trendline="ols"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.scatter(
                correlation_data,
                x='Source_Count',
                y='Confidence',
                title="Confidence vs Source Count",
                trendline="ols"
            )
            st.plotly_chart(fig, use_container_width=True)
