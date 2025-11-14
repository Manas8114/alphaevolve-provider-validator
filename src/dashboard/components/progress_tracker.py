"""
Progress tracker component for the Streamlit dashboard.
"""

import streamlit as st
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List


class ProgressTracker:
    """Progress tracker component for real-time validation progress."""
    
    def __init__(self):
        pass
    
    def render(self):
        """Render the progress tracker."""
        st.subheader("🔄 Real-Time Progress")
        
        # Overall progress
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Overall progress bar
            progress = 0.78  # 78% complete
            st.progress(progress)
            st.write(f"**Overall Progress:** {progress:.1%} (1,156 of 1,247 providers)")
        
        with col2:
            # ETA calculation
            st.metric("ETA", "12 min", help="Estimated time to completion")
        
        # Agent-specific progress
        st.subheader("🤖 Agent Progress")
        
        agents = [
            {"name": "Data Validator", "progress": 0.95, "status": "completed", "processed": 1184, "total": 1247},
            {"name": "Enrichment Agent", "progress": 0.87, "status": "running", "processed": 1083, "total": 1247},
            {"name": "QA Agent", "progress": 0.72, "status": "running", "processed": 897, "total": 1247},
            {"name": "Directory Manager", "progress": 0.65, "status": "running", "processed": 810, "total": 1247}
        ]
        
        for agent in agents:
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                st.write(f"**{agent['name']}**")
                st.progress(agent['progress'])
                st.write(f"{agent['processed']}/{agent['total']} providers")
            
            with col2:
                status_color = {
                    "completed": "🟢",
                    "running": "🟡",
                    "pending": "⚪",
                    "failed": "🔴"
                }.get(agent['status'], "⚪")
                st.write(f"{status_color} {agent['status'].title()}")
            
            with col3:
                if agent['status'] == 'running':
                    st.write("⏱️ 2.3s avg")
                elif agent['status'] == 'completed':
                    st.write("✅ Done")
                else:
                    st.write("⏳ Waiting")
        
        # Recent activity
        st.subheader("📝 Recent Activity")
        
        activities = [
            {"time": "14:32:15", "agent": "Data Validator", "action": "Validated provider #1247", "status": "success"},
            {"time": "14:32:12", "agent": "Enrichment Agent", "action": "Enriched provider #1246", "status": "success"},
            {"time": "14:32:08", "agent": "QA Agent", "action": "Quality check completed", "status": "success"},
            {"time": "14:32:05", "agent": "Data Validator", "action": "API call to NPI Registry", "status": "success"},
            {"time": "14:32:01", "agent": "Directory Manager", "action": "Updated provider #1245", "status": "success"},
            {"time": "14:31:58", "agent": "Enrichment Agent", "action": "Scraped hospital affiliation", "status": "success"},
            {"time": "14:31:55", "agent": "Data Validator", "action": "Phone validation failed", "status": "warning"},
            {"time": "14:31:52", "agent": "QA Agent", "action": "Flagged provider #1244", "status": "warning"}
        ]
        
        # Create activity log
        for activity in activities[:8]:  # Show last 8 activities
            col1, col2, col3 = st.columns([1, 3, 1])
            
            with col1:
                st.write(f"`{activity['time']}`")
            
            with col2:
                st.write(f"{activity['agent']}: {activity['action']}")
            
            with col3:
                if activity['status'] == 'success':
                    st.write("✅")
                elif activity['status'] == 'warning':
                    st.write("⚠️")
                elif activity['status'] == 'error':
                    st.write("❌")
                else:
                    st.write("ℹ️")
        
        # Performance metrics
        st.subheader("⚡ Performance Metrics")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Current Speed", "47/min", "8", help="Providers processed per minute")
        
        with col2:
            st.metric("Peak Speed", "62/min", help="Highest processing speed achieved")
        
        with col3:
            st.metric("Avg Processing Time", "1.3s", "-0.2s", help="Average time per provider")
        
        # System health
        st.subheader("🏥 System Health")
        
        health_metrics = [
            {"component": "Database", "status": "healthy", "response_time": "12ms"},
            {"component": "NPI API", "status": "healthy", "response_time": "245ms"},
            {"component": "Maps API", "status": "healthy", "response_time": "189ms"},
            {"component": "Phone API", "status": "degraded", "response_time": "1.2s"},
            {"component": "Cache", "status": "healthy", "response_time": "3ms"}
        ]
        
        for metric in health_metrics:
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.write(f"**{metric['component']}**")
            
            with col2:
                if metric['status'] == 'healthy':
                    st.write("🟢 Healthy")
                elif metric['status'] == 'degraded':
                    st.write("🟡 Degraded")
                else:
                    st.write("🔴 Unhealthy")
            
            with col3:
                st.write(f"`{metric['response_time']}`")
    
    def render_agent_progress(self, agent_name: str, progress: float, status: str):
        """Render progress for a specific agent."""
        st.write(f"**{agent_name}**")
        
        if status == "running":
            st.progress(progress)
            st.write(f"Processing... {progress:.1%}")
        elif status == "completed":
            st.progress(1.0)
            st.write("✅ Completed")
        elif status == "failed":
            st.progress(0.0)
            st.write("❌ Failed")
        else:
            st.progress(0.0)
            st.write("⏳ Pending")
    
    def render_validation_funnel(self):
        """Render validation funnel visualization."""
        st.subheader("🔄 Validation Funnel")
        
        funnel_data = {
            "Stage": ["Input", "Data Validation", "Enrichment", "QA Check", "Directory Update", "Completed"],
            "Count": [1247, 1184, 1083, 897, 810, 756],
            "Percentage": [100, 95, 87, 72, 65, 61]
        }
        
        # Create funnel chart
        import plotly.graph_objects as go
        
        fig = go.Figure(go.Funnel(
            y=funnel_data["Stage"],
            x=funnel_data["Count"],
            textinfo="value+percent initial",
            marker={"color": ["#6366f1", "#8b5cf6", "#ec4899", "#f59e0b", "#10b981", "#059669"]}
        ))
        
        fig.update_layout(
            title="Validation Funnel",
            funnelmode="stack",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
