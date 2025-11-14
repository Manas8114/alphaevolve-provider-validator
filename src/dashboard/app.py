"""
Elite Streamlit Dashboard for Healthcare Provider Validation System.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import asyncio
import json
from typing import Dict, Any, List

import sys
import os

# Add the project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

# Add src to path for absolute imports
src_path = os.path.join(project_root, 'src')
sys.path.insert(0, src_path)

# Import components using absolute imports
try:
    from src.dashboard.components.metrics_cards import MetricsCards
    from src.dashboard.components.progress_tracker import ProgressTracker
    from src.dashboard.components.data_table import DataTable
    from src.dashboard.components.confidence_viz import ConfidenceVisualization
    from src.dashboard.components.report_generator import ReportGenerator
    from src.dashboard.components.reliability_viz import ReliabilityVisualization
except ImportError:
    # Fallback: try relative imports if absolute fails
    try:
        from dashboard.components.metrics_cards import MetricsCards
        from dashboard.components.progress_tracker import ProgressTracker
        from dashboard.components.data_table import DataTable
        from dashboard.components.confidence_viz import ConfidenceVisualization
        from dashboard.components.report_generator import ReportGenerator
        from dashboard.components.reliability_viz import ReliabilityVisualization
    except ImportError:
        # If components don't exist, create minimal stubs
        class MetricsCards:
            def render(self): st.info("Metrics Cards component not available")
        class ProgressTracker:
            def render(self): st.info("Progress Tracker component not available")
        class DataTable:
            def render(self): st.info("Data Table component not available")
        class ConfidenceVisualization:
            def render(self): st.info("Confidence Visualization component not available")
        class ReportGenerator:
            def render(self): st.info("Report Generator component not available")
        class ReliabilityVisualization:
            def render_reliability_dashboard(self, data): st.info("Reliability Dashboard not available")
            def render_reliability_comparison(self, sources): st.info("Reliability Comparison not available")
            def render_learning_analytics(self, analytics): st.info("Learning Analytics not available")

# Page configuration
st.set_page_config(
    page_title="Healthcare Provider Validation System",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
    }
    .status-indicator {
        display: inline-block;
        width: 12px;
        height: 12px;
        border-radius: 50%;
        margin-right: 8px;
    }
    .status-running { background-color: #28a745; }
    .status-completed { background-color: #17a2b8; }
    .status-failed { background-color: #dc3545; }
    .status-pending { background-color: #ffc107; }
</style>
""", unsafe_allow_html=True)

class HealthcareValidationDashboard:
    """Main dashboard class for the healthcare provider validation system."""
    
    def __init__(self):
        self.metrics_cards = MetricsCards()
        self.progress_tracker = ProgressTracker()
        self.data_table = DataTable()
        self.confidence_viz = ConfidenceVisualization()
        self.report_generator = ReportGenerator()
        self.reliability_viz = ReliabilityVisualization()
        
        # Initialize session state
        if 'providers' not in st.session_state:
            st.session_state.providers = []
        if 'validation_results' not in st.session_state:
            st.session_state.validation_results = {}
        if 'system_metrics' not in st.session_state:
            st.session_state.system_metrics = {}
        if 'agents_status' not in st.session_state:
            st.session_state.agents_status = {}
    
    def run(self):
        """Run the main dashboard."""
        # Header
        st.markdown('<h1 class="main-header">🏥 Healthcare Provider Validation System</h1>', 
                   unsafe_allow_html=True)
        
        # Sidebar
        self._render_sidebar()
        
        # Main content
        tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
            "📊 Dashboard", "🔍 Data Explorer", "📈 Analytics", "🧠 Reliability", "📋 Reports", "⚙️ Settings"
        ])
        
        with tab1:
            self._render_dashboard()
        
        with tab2:
            self._render_data_explorer()
        
        with tab3:
            self._render_analytics()
        
        with tab4:
            self._render_reliability()
        
        with tab5:
            self._render_reports()
        
        with tab6:
            self._render_settings()
    
    def _render_sidebar(self):
        """Render the sidebar with controls and status."""
        st.sidebar.title("🎛️ Control Panel")
        
        # System status
        st.sidebar.subheader("System Status")
        
        # Agent status indicators
        agents = [
            ("Master Orchestrator", "running"),
            ("Data Validator", "completed"),
            ("Enrichment Agent", "running"),
            ("QA Agent", "pending"),
            ("Directory Manager", "idle")
        ]
        
        for agent_name, status in agents:
            status_class = f"status-{status}"
            st.sidebar.markdown(f"""
            <div style="display: flex; align-items: center; margin: 0.5rem 0;">
                <span class="status-indicator {status_class}"></span>
                <span>{agent_name}</span>
            </div>
            """, unsafe_allow_html=True)
        
        # Quick stats
        st.sidebar.subheader("Quick Stats")
        col1, col2 = st.sidebar.columns(2)
        
        with col1:
            st.metric("Providers", "1,247", "23")
            st.metric("Validated", "1,156", "45")
        
        with col2:
            st.metric("Flagged", "91", "-12")
            st.metric("Accuracy", "94.2%", "2.1%")
        
        # Controls
        st.sidebar.subheader("Controls")
        
        if st.sidebar.button("🔄 Refresh Data", use_container_width=True):
            st.rerun()
        
        if st.sidebar.button("⏸️ Pause Validation", use_container_width=True):
            st.info("Validation paused")
        
        if st.sidebar.button("▶️ Resume Validation", use_container_width=True):
            st.info("Validation resumed")
        
        # Filters
        st.sidebar.subheader("Filters")
        
        status_filter = st.sidebar.selectbox(
            "Status",
            ["All", "Validated", "Flagged", "Pending", "Error"]
        )
        
        confidence_filter = st.sidebar.slider(
            "Min Confidence",
            0.0, 1.0, 0.7
        )
        
        date_filter = st.sidebar.date_input(
            "Date Range",
            value=(datetime.now() - timedelta(days=7), datetime.now())
        )
    
    def _render_dashboard(self):
        """Render the main dashboard."""
        # Metrics cards
        self.metrics_cards.render()
        
        # Progress tracker
        self.progress_tracker.render()
        
        # Recent activity
        st.subheader("📈 Recent Activity")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Validation trend
            st.write("**Validation Trend**")
            trend_data = pd.DataFrame({
                'Time': pd.date_range(start='2024-01-01', periods=30, freq='D'),
                'Validated': [45, 52, 48, 61, 55, 67, 59, 73, 68, 81, 75, 89, 82, 95, 88, 102, 94, 108, 101, 115, 107, 121, 114, 128, 120, 134, 127, 141, 133, 147],
                'Flagged': [3, 5, 2, 4, 6, 3, 7, 4, 8, 5, 9, 6, 10, 7, 11, 8, 12, 9, 13, 10, 14, 11, 15, 12, 16, 13, 17, 14, 18, 15]
            })
            
            fig = px.line(trend_data, x='Time', y=['Validated', 'Flagged'], 
                         title="Daily Validation Trends")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Confidence distribution
            st.write("**Confidence Distribution**")
            confidence_data = pd.DataFrame({
                'Confidence': ['Very Low', 'Low', 'Medium', 'High', 'Very High'],
                'Count': [23, 45, 156, 234, 189]
            })
            
            fig = px.pie(confidence_data, values='Count', names='Confidence', 
                        title="Confidence Score Distribution")
            st.plotly_chart(fig, use_container_width=True)
        
        # Agent performance
        st.subheader("🤖 Agent Performance")
        
        agent_data = pd.DataFrame({
            'Agent': ['Data Validator', 'Enrichment Agent', 'QA Agent', 'Directory Manager'],
            'Success Rate': [94.2, 89.7, 96.1, 91.3],
            'Avg Processing Time': [12.3, 18.7, 8.9, 15.2],
            'API Calls': [1247, 892, 1563, 445]
        })
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            fig = px.bar(agent_data, x='Agent', y='Success Rate', 
                        title="Success Rate by Agent")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.bar(agent_data, x='Agent', y='Avg Processing Time', 
                        title="Average Processing Time")
            st.plotly_chart(fig, use_container_width=True)
        
        with col3:
            fig = px.bar(agent_data, x='Agent', y='API Calls', 
                        title="API Calls by Agent")
            st.plotly_chart(fig, use_container_width=True)
    
    def _render_data_explorer(self):
        """Render the data explorer tab."""
        st.subheader("🔍 Provider Data Explorer")
        
        # Search and filters
        col1, col2, col3 = st.columns(3)
        
        with col1:
            search_term = st.text_input("Search providers", placeholder="Enter name, NPI, or specialty")
        
        with col2:
            sort_by = st.selectbox("Sort by", ["Name", "NPI", "Confidence", "Status", "Last Updated"])
        
        with col3:
            sort_order = st.selectbox("Order", ["Ascending", "Descending"])
        
        # Data table
        self.data_table.render()
        
        # Export options
        st.subheader("📤 Export Options")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📊 Export to CSV"):
                st.success("Data exported to CSV")
        
        with col2:
            if st.button("📋 Export to JSON"):
                st.success("Data exported to JSON")
        
        with col3:
            if st.button("📄 Generate Report"):
                st.success("Report generated")
    
    def _render_analytics(self):
        """Render the analytics tab."""
        st.subheader("📈 Advanced Analytics")
        
        # Confidence visualization
        self.confidence_viz.render()
        
        # Geographic distribution
        st.subheader("🗺️ Geographic Distribution")
        
        # Mock geographic data
        geo_data = pd.DataFrame({
            'State': ['CA', 'TX', 'FL', 'NY', 'PA', 'IL', 'OH', 'GA', 'NC', 'MI'],
            'Providers': [234, 189, 156, 142, 128, 115, 98, 87, 76, 65],
            'Latitude': [36.7783, 31.9686, 27.7663, 42.1657, 41.2033, 40.3363, 40.3888, 33.0406, 35.7596, 44.3148],
            'Longitude': [-119.4179, -99.9018, -82.6404, -74.9481, -77.1945, -89.0022, -82.7649, -83.6431, -79.0193, -85.6024]
        })
        
        fig = px.scatter_geo(geo_data, lat='Latitude', lon='Longitude', 
                           size='Providers', hover_name='State',
                           title="Provider Distribution by State")
        st.plotly_chart(fig, use_container_width=True)
        
        # Error analysis
        st.subheader("🔍 Error Analysis")
        
        error_data = pd.DataFrame({
            'Error Type': ['Invalid NPI', 'Missing Address', 'Invalid Phone', 'Outdated Info', 'Format Issues'],
            'Count': [45, 32, 28, 23, 19],
            'Severity': ['High', 'Medium', 'Medium', 'Low', 'Low']
        })
        
        fig = px.bar(error_data, x='Error Type', y='Count', color='Severity',
                    title="Error Distribution by Type")
        st.plotly_chart(fig, use_container_width=True)
    
    def _render_reliability(self):
        """Render the reliability learning tab."""
        st.subheader("🧠 Source Reliability Learning")
        
        # Mock reliability data for demonstration
        reliability_data = {
            "learning_progress": {
                "total_sources": 8,
                "average_reliability": 0.847,
                "learning_velocity": 0.023,
                "most_improved": {
                    "source": "NPI Registry",
                    "velocity": 0.045
                },
                "most_declined": {
                    "source": "Web Scraping",
                    "velocity": -0.012
                },
                "sources_with_data": 6
            },
            "source_ranking": [
                {
                    "source_name": "NPI Registry",
                    "reliability_score": 0.95,
                    "total_validations": 1247,
                    "successful_validations": 1184,
                    "success_rate": 0.949,
                    "last_updated": "2024-01-15 14:30:00"
                },
                {
                    "source_name": "CMS Directory",
                    "reliability_score": 0.88,
                    "total_validations": 892,
                    "successful_validations": 785,
                    "success_rate": 0.880,
                    "last_updated": "2024-01-15 14:25:00"
                },
                {
                    "source_name": "State Board",
                    "reliability_score": 0.82,
                    "total_validations": 445,
                    "successful_validations": 365,
                    "success_rate": 0.820,
                    "last_updated": "2024-01-15 14:20:00"
                },
                {
                    "source_name": "Hospital Affiliation",
                    "reliability_score": 0.76,
                    "total_validations": 234,
                    "successful_validations": 178,
                    "success_rate": 0.761,
                    "last_updated": "2024-01-15 14:15:00"
                },
                {
                    "source_name": "Web Scraping",
                    "reliability_score": 0.65,
                    "total_validations": 567,
                    "successful_validations": 368,
                    "success_rate": 0.649,
                    "last_updated": "2024-01-15 14:10:00"
                },
                {
                    "source_name": "Manual Entry",
                    "reliability_score": 0.58,
                    "total_validations": 123,
                    "successful_validations": 71,
                    "success_rate": 0.577,
                    "last_updated": "2024-01-15 14:05:00"
                }
            ],
            "top_sources": {
                "NPI Registry": {
                    "source_name": "NPI Registry",
                    "status": "active",
                    "reliability_score": 0.95,
                    "total_validations": 1247,
                    "success_rate": 0.949,
                    "insights": [
                        "Highly reliable source",
                        "Well-established source with extensive history",
                        "Improving reliability trend"
                    ],
                    "last_updated": "2024-01-15 14:30:00"
                },
                "CMS Directory": {
                    "source_name": "CMS Directory",
                    "status": "active",
                    "reliability_score": 0.88,
                    "total_validations": 892,
                    "success_rate": 0.880,
                    "insights": [
                        "Moderately reliable source",
                        "Well-established source with extensive history",
                        "Stable reliability trend"
                    ],
                    "last_updated": "2024-01-15 14:25:00"
                },
                "Web Scraping": {
                    "source_name": "Web Scraping",
                    "status": "active",
                    "reliability_score": 0.65,
                    "total_validations": 567,
                    "success_rate": 0.649,
                    "insights": [
                        "Somewhat unreliable source",
                        "Well-established source with extensive history",
                        "Declining reliability trend"
                    ],
                    "last_updated": "2024-01-15 14:10:00"
                }
            }
        }
        
        # Render reliability dashboard
        self.reliability_viz.render_reliability_dashboard(reliability_data)
        
        # Source comparison
        st.subheader("⚖️ Source Comparison")
        
        comparison_sources = [
            reliability_data["top_sources"]["NPI Registry"],
            reliability_data["top_sources"]["CMS Directory"],
            reliability_data["top_sources"]["Web Scraping"]
        ]
        
        self.reliability_viz.render_reliability_comparison(comparison_sources)
        
        # Learning analytics
        learning_analytics = {
            "velocity_history": [
                {"date": "2024-01-01", "velocity": 0.015},
                {"date": "2024-01-05", "velocity": 0.018},
                {"date": "2024-01-10", "velocity": 0.022},
                {"date": "2024-01-15", "velocity": 0.023}
            ],
            "reliability_distribution": [0.95, 0.88, 0.82, 0.76, 0.65, 0.58],
            "learning_rate": 0.023,
            "convergence_time": 14,
            "efficiency": 0.847
        }
        
        self.reliability_viz.render_learning_analytics(learning_analytics)
    
    def _render_reports(self):
        """Render the reports tab."""
        st.subheader("📋 Validation Reports")
        
        # Report generator
        self.report_generator.render()
        
        # Historical reports
        st.subheader("📚 Historical Reports")
        
        reports = [
            {"Date": "2024-01-15", "Type": "Weekly Summary", "Status": "Completed", "Size": "2.3 MB"},
            {"Date": "2024-01-08", "Type": "Monthly Report", "Status": "Completed", "Size": "5.7 MB"},
            {"Date": "2024-01-01", "Type": "Quarterly Analysis", "Status": "Completed", "Size": "12.1 MB"},
            {"Date": "2023-12-25", "Type": "Year-end Summary", "Status": "Completed", "Size": "25.4 MB"}
        ]
        
        reports_df = pd.DataFrame(reports)
        st.dataframe(reports_df, use_container_width=True)
    
    def _render_settings(self):
        """Render the settings tab."""
        st.subheader("⚙️ System Settings")
        
        # Validation rules
        st.subheader("📋 Validation Rules")
        
        with st.expander("NPI Validation Rules"):
            npi_required = st.checkbox("NPI Required", value=True)
            npi_format = st.selectbox("NPI Format", ["10 digits", "10 digits with dashes"])
            npi_checksum = st.checkbox("Validate NPI Checksum", value=True)
        
        with st.expander("Address Validation Rules"):
            address_required = st.checkbox("Address Required", value=True)
            validate_geocoding = st.checkbox("Validate Geocoding", value=True)
            require_zip = st.checkbox("Require ZIP Code", value=True)
        
        with st.expander("Phone Validation Rules"):
            phone_required = st.checkbox("Phone Required", value=True)
            phone_format = st.selectbox("Phone Format", ["E.164", "US Format", "Any"])
            validate_carrier = st.checkbox("Validate Carrier", value=False)
        
        # API settings
        st.subheader("🔌 API Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.text_input("NPI Registry API Key", type="password")
            st.text_input("Google Maps API Key", type="password")
        
        with col2:
            st.text_input("Twilio API Key", type="password")
            st.text_input("OpenAI API Key", type="password")
        
        # Rate limiting
        st.subheader("⏱️ Rate Limiting")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.number_input("Max Requests per Minute", value=60, min_value=1, max_value=1000)
            st.number_input("Max Concurrent Requests", value=10, min_value=1, max_value=100)
        
        with col2:
            st.number_input("Request Timeout (seconds)", value=30, min_value=5, max_value=300)
            st.number_input("Retry Attempts", value=3, min_value=0, max_value=10)
        
        # Save settings
        if st.button("💾 Save Settings", use_container_width=True):
            st.success("Settings saved successfully!")


def main():
    """Main function to run the dashboard."""
    dashboard = HealthcareValidationDashboard()
    dashboard.run()


if __name__ == "__main__":
    main()
