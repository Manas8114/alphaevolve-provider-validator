"""
Reliability visualization components for the Streamlit dashboard.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import asyncio


class ReliabilityVisualization:
    """Visualization components for source reliability tracking."""
    
    def __init__(self):
        self.logger = None  # Would be injected
    
    def render_reliability_dashboard(self, reliability_data: Dict[str, Any]):
        """
        Render the main reliability dashboard.
        
        Args:
            reliability_data: Reliability insights data
        """
        st.subheader("🧠 Source Reliability Learning Dashboard")
        
        # Learning progress metrics
        self._render_learning_progress(reliability_data.get("learning_progress", {}))
        
        # Source ranking table
        self._render_source_ranking(reliability_data.get("source_ranking", []))
        
        # Reliability trends
        self._render_reliability_trends(reliability_data.get("top_sources", {}))
        
        # Learning insights
        self._render_learning_insights(reliability_data)
    
    def _render_learning_progress(self, progress_data: Dict[str, Any]):
        """Render learning progress metrics."""
        st.subheader("📈 Learning Progress")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Total Sources",
                progress_data.get("total_sources", 0),
                help="Number of data sources being tracked"
            )
        
        with col2:
            avg_reliability = progress_data.get("average_reliability", 0.5)
            st.metric(
                "Average Reliability",
                f"{avg_reliability:.1%}",
                help="Overall reliability across all sources"
            )
        
        with col3:
            learning_velocity = progress_data.get("learning_velocity", 0.0)
            st.metric(
                "Learning Velocity",
                f"{learning_velocity:+.3f}",
                help="Rate of reliability improvement per day"
            )
        
        with col4:
            sources_with_data = progress_data.get("sources_with_data", 0)
            st.metric(
                "Active Sources",
                sources_with_data,
                help="Sources with sufficient data for analysis"
            )
        
        # Most improved/declined sources
        most_improved = progress_data.get("most_improved")
        most_declined = progress_data.get("most_declined")
        
        if most_improved or most_declined:
            st.subheader("🏆 Learning Highlights")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if most_improved:
                    st.success(
                        f"**Most Improved:** {most_improved['source']}\n"
                        f"Velocity: {most_improved['velocity']:+.3f}"
                    )
                else:
                    st.info("No significant improvements detected")
            
            with col2:
                if most_declined:
                    st.warning(
                        f"**Needs Attention:** {most_declined['source']}\n"
                        f"Velocity: {most_declined['velocity']:+.3f}"
                    )
                else:
                    st.info("No significant declines detected")
    
    def _render_source_ranking(self, source_ranking: List[Dict[str, Any]]):
        """Render source ranking table."""
        st.subheader("📊 Source Reliability Ranking")
        
        if not source_ranking:
            st.info("No source reliability data available")
            return
        
        # Create DataFrame
        df = pd.DataFrame(source_ranking)
        
        # Format columns
        df['reliability_score'] = df['reliability_score'].apply(lambda x: f"{x:.1%}")
        df['success_rate'] = df['success_rate'].apply(lambda x: f"{x:.1%}")
        df['last_updated'] = pd.to_datetime(df['last_updated']).dt.strftime('%Y-%m-%d %H:%M')
        
        # Rename columns for display
        df_display = df.rename(columns={
            'source_name': 'Source',
            'reliability_score': 'Reliability',
            'total_validations': 'Validations',
            'success_rate': 'Success Rate',
            'last_updated': 'Last Updated'
        })
        
        # Display table with color coding
        st.dataframe(
            df_display,
            use_container_width=True,
            hide_index=True
        )
        
        # Reliability distribution chart
        fig = px.bar(
            df, 
            x='source_name', 
            y='reliability_score',
            title="Source Reliability Scores",
            color='reliability_score',
            color_continuous_scale='RdYlGn'
        )
        fig.update_layout(
            xaxis_title="Source",
            yaxis_title="Reliability Score",
            xaxis_tickangle=-45
        )
        st.plotly_chart(fig, use_container_width=True)
    
    def _render_reliability_trends(self, top_sources: Dict[str, Any]):
        """Render reliability trends for top sources."""
        st.subheader("📈 Reliability Trends")
        
        if not top_sources:
            st.info("No trend data available")
            return
        
        # Create trend data for visualization
        trend_data = []
        for source_name, source_data in top_sources.items():
            if source_data.get("status") == "active":
                trend_data.append({
                    "Source": source_name,
                    "Reliability": source_data.get("reliability_score", 0.5),
                    "Validations": source_data.get("total_validations", 0),
                    "Success Rate": source_data.get("success_rate", 0.0)
                })
        
        if not trend_data:
            st.info("No active sources with trend data")
            return
        
        df = pd.DataFrame(trend_data)
        
        # Reliability vs Success Rate scatter plot
        fig = px.scatter(
            df,
            x='Success Rate',
            y='Reliability',
            size='Validations',
            hover_name='Source',
            title="Source Performance: Success Rate vs Reliability",
            color='Reliability',
            color_continuous_scale='RdYlGn'
        )
        fig.update_layout(
            xaxis_title="Success Rate",
            yaxis_title="Reliability Score"
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Validations distribution
        fig = px.bar(
            df,
            x='Source',
            y='Validations',
            title="Validation Volume by Source",
            color='Reliability',
            color_continuous_scale='RdYlGn'
        )
        fig.update_layout(
            xaxis_title="Source",
            yaxis_title="Number of Validations",
            xaxis_tickangle=-45
        )
        st.plotly_chart(fig, use_container_width=True)
    
    def _render_learning_insights(self, reliability_data: Dict[str, Any]):
        """Render learning insights and recommendations."""
        st.subheader("💡 Learning Insights")
        
        # Get insights for each source
        top_sources = reliability_data.get("top_sources", {})
        
        if not top_sources:
            st.info("No insights available")
            return
        
        # Create insights summary
        insights_summary = []
        for source_name, source_data in top_sources.items():
            insights = source_data.get("insights", [])
            if insights:
                insights_summary.append({
                    "Source": source_name,
                    "Insights": " | ".join(insights[:3])  # Show first 3 insights
                })
        
        if insights_summary:
            df_insights = pd.DataFrame(insights_summary)
            st.dataframe(df_insights, use_container_width=True, hide_index=True)
        
        # Recommendations
        st.subheader("🎯 Recommendations")
        
        recommendations = []
        
        # Analyze data for recommendations
        source_ranking = reliability_data.get("source_ranking", [])
        if source_ranking:
            # Find unreliable sources
            unreliable_sources = [
                s for s in source_ranking 
                if s.get("reliability_score", 0.5) < 0.6
            ]
            
            if unreliable_sources:
                recommendations.append(
                    f"⚠️ **{len(unreliable_sources)} sources have low reliability** "
                    f"({', '.join([s['source_name'] for s in unreliable_sources[:3]])})"
                )
            
            # Find sources with low validation count
            low_validation_sources = [
                s for s in source_ranking 
                if s.get("total_validations", 0) < 10
            ]
            
            if low_validation_sources:
                recommendations.append(
                    f"📊 **{len(low_validation_sources)} sources need more data** "
                    f"for reliable assessment"
                )
        
        # Learning velocity recommendations
        learning_progress = reliability_data.get("learning_progress", {})
        learning_velocity = learning_progress.get("learning_velocity", 0.0)
        
        if learning_velocity < -0.01:
            recommendations.append(
                "📉 **System reliability is declining** - investigate recent changes"
            )
        elif learning_velocity > 0.01:
            recommendations.append(
                "📈 **System is learning and improving** - continue current approach"
            )
        
        # Display recommendations
        if recommendations:
            for i, rec in enumerate(recommendations, 1):
                st.write(f"{i}. {rec}")
        else:
            st.success("✅ All sources are performing well!")
    
    def render_source_detail(self, source_name: str, source_data: Dict[str, Any]):
        """
        Render detailed view for a specific source.
        
        Args:
            source_name: Name of the source
            source_data: Detailed source data
        """
        st.subheader(f"🔍 Source Detail: {source_name}")
        
        # Source status and metrics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                "Reliability Score",
                f"{source_data.get('reliability_score', 0.5):.1%}",
                help="Current reliability score"
            )
        
        with col2:
            st.metric(
                "Total Validations",
                source_data.get("total_validations", 0),
                help="Number of validations performed"
            )
        
        with col3:
            st.metric(
                "Success Rate",
                f"{source_data.get('success_rate', 0.0):.1%}",
                help="Percentage of successful validations"
            )
        
        # Source insights
        insights = source_data.get("insights", [])
        if insights:
            st.subheader("📋 Source Insights")
            for insight in insights:
                st.write(f"• {insight}")
        
        # Status indicator
        status = source_data.get("status", "unknown")
        if status == "active":
            st.success("✅ Source is active and performing well")
        elif status == "new":
            st.info("🆕 New source - more data needed for assessment")
        elif status == "error":
            st.error("❌ Error analyzing source")
        else:
            st.warning(f"⚠️ Unknown status: {status}")
    
    def render_reliability_comparison(self, sources_data: List[Dict[str, Any]]):
        """
        Render comparison between multiple sources.
        
        Args:
            sources_data: List of source data dictionaries
        """
        st.subheader("⚖️ Source Comparison")
        
        if not sources_data:
            st.info("No sources to compare")
            return
        
        # Create comparison DataFrame
        comparison_data = []
        for source in sources_data:
            comparison_data.append({
                "Source": source.get("source_name", "Unknown"),
                "Reliability": source.get("reliability_score", 0.5),
                "Validations": source.get("total_validations", 0),
                "Success Rate": source.get("success_rate", 0.0),
                "Status": source.get("status", "unknown")
            })
        
        df = pd.DataFrame(comparison_data)
        
        # Comparison table
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        # Comparison charts
        col1, col2 = st.columns(2)
        
        with col1:
            # Reliability comparison
            fig = px.bar(
                df,
                x='Source',
                y='Reliability',
                title="Reliability Comparison",
                color='Reliability',
                color_continuous_scale='RdYlGn'
            )
            fig.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Success rate vs validations
            fig = px.scatter(
                df,
                x='Validations',
                y='Success Rate',
                size='Reliability',
                hover_name='Source',
                title="Success Rate vs Validation Volume",
                color='Reliability',
                color_continuous_scale='RdYlGn'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    def render_learning_analytics(self, learning_data: Dict[str, Any]):
        """
        Render advanced learning analytics.
        
        Args:
            learning_data: Learning analytics data
        """
        st.subheader("🧮 Learning Analytics")
        
        # Learning velocity over time
        if "velocity_history" in learning_data:
            velocity_df = pd.DataFrame(learning_data["velocity_history"])
            
            fig = px.line(
                velocity_df,
                x='date',
                y='velocity',
                title="Learning Velocity Over Time",
                markers=True
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Reliability distribution
        if "reliability_distribution" in learning_data:
            dist_data = learning_data["reliability_distribution"]
            
            fig = px.histogram(
                x=dist_data,
                title="Reliability Score Distribution",
                nbins=20
            )
            fig.update_layout(
                xaxis_title="Reliability Score",
                yaxis_title="Frequency"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Learning efficiency metrics
        st.subheader("📊 Learning Efficiency")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                "Learning Rate",
                f"{learning_data.get('learning_rate', 0.0):.3f}",
                help="Rate of reliability improvement"
            )
        
        with col2:
            st.metric(
                "Convergence Time",
                f"{learning_data.get('convergence_time', 0)} days",
                help="Time to reach stable reliability"
            )
        
        with col3:
            st.metric(
                "Learning Efficiency",
                f"{learning_data.get('efficiency', 0.0):.1%}",
                help="Overall learning efficiency"
            )
