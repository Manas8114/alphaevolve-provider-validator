"""
Data table component for the Streamlit dashboard.
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from typing import Dict, Any, List, Optional


class DataTable:
    """Data table component for displaying provider data."""
    
    def __init__(self):
        pass
    
    def render(self):
        """Render the data table."""
        st.subheader("📋 Provider Data Table")
        
        # Generate sample data
        sample_data = self._generate_sample_data()
        
        # Search and filter controls
        col1, col2, col3 = st.columns(3)
        
        with col1:
            search_term = st.text_input("🔍 Search", placeholder="Name, NPI, or specialty")
        
        with col2:
            status_filter = st.selectbox("Status", ["All", "Validated", "Flagged", "Pending", "Error"])
        
        with col3:
            confidence_filter = st.slider("Min Confidence", 0.0, 1.0, 0.7)
        
        # Filter data
        filtered_data = self._filter_data(sample_data, search_term, status_filter, confidence_filter)
        
        # Display data table
        st.dataframe(
            filtered_data,
            use_container_width=True,
            hide_index=True,
            column_config={
                "confidence": st.column_config.ProgressColumn(
                    "Confidence",
                    help="Validation confidence score",
                    min_value=0,
                    max_value=1,
                ),
                "status": st.column_config.TextColumn(
                    "Status",
                    help="Validation status"
                ),
                "last_updated": st.column_config.DatetimeColumn(
                    "Last Updated",
                    help="Last validation timestamp"
                )
            }
        )
        
        # Summary statistics
        st.subheader("📊 Summary Statistics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Records", len(filtered_data))
        
        with col2:
            validated_count = len(filtered_data[filtered_data['status'] == 'Validated'])
            st.metric("Validated", validated_count)
        
        with col3:
            flagged_count = len(filtered_data[filtered_data['status'] == 'Flagged'])
            st.metric("Flagged", flagged_count)
        
        with col4:
            avg_confidence = filtered_data['confidence'].mean()
            st.metric("Avg Confidence", f"{avg_confidence:.2f}")
    
    def _generate_sample_data(self) -> pd.DataFrame:
        """Generate sample provider data."""
        import random
        
        specialties = [
            "Family Medicine", "Internal Medicine", "Cardiology", "Dermatology",
            "Emergency Medicine", "Pediatrics", "Psychiatry", "Radiology",
            "Surgery", "Orthopedics", "Neurology", "Oncology"
        ]
        
        statuses = ["Validated", "Flagged", "Pending", "Error"]
        
        data = []
        for i in range(200):
            data.append({
                "id": f"PROV-{i+1:04d}",
                "name": f"Dr. {self._generate_random_name()}",
                "npi": f"{random.randint(1000000000, 9999999999)}",
                "specialty": random.choice(specialties),
                "status": random.choices(statuses, weights=[70, 15, 10, 5])[0],
                "confidence": round(random.uniform(0.3, 1.0), 2),
                "phone": f"({random.randint(200, 999)}) {random.randint(200, 999)}-{random.randint(1000, 9999)}",
                "email": f"dr{random.randint(1, 999)}@example.com",
                "city": random.choice(["New York", "Los Angeles", "Chicago", "Houston", "Phoenix"]),
                "state": random.choice(["NY", "CA", "IL", "TX", "AZ"]),
                "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
        
        return pd.DataFrame(data)
    
    def _generate_random_name(self) -> str:
        """Generate a random name."""
        first_names = [
            "John", "Jane", "Michael", "Sarah", "David", "Lisa", "Robert", "Jennifer",
            "William", "Elizabeth", "James", "Mary", "Richard", "Patricia", "Charles",
            "Linda", "Thomas", "Barbara", "Christopher", "Susan"
        ]
        
        last_names = [
            "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller",
            "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez",
            "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin"
        ]
        
        import random
        return f"{random.choice(first_names)} {random.choice(last_names)}"
    
    def _filter_data(self, data: pd.DataFrame, search_term: str, status_filter: str, 
                    confidence_filter: float) -> pd.DataFrame:
        """Filter data based on search criteria."""
        filtered = data.copy()
        
        # Search filter
        if search_term:
            search_mask = (
                filtered['name'].str.contains(search_term, case=False, na=False) |
                filtered['npi'].str.contains(search_term, case=False, na=False) |
                filtered['specialty'].str.contains(search_term, case=False, na=False)
            )
            filtered = filtered[search_mask]
        
        # Status filter
        if status_filter != "All":
            filtered = filtered[filtered['status'] == status_filter]
        
        # Confidence filter
        filtered = filtered[filtered['confidence'] >= confidence_filter]
        
        return filtered
    
    def render_provider_detail(self, provider_id: str):
        """Render detailed view for a specific provider."""
        st.subheader(f"👤 Provider Detail: {provider_id}")
        
        # Mock provider detail data
        provider_data = {
            "id": provider_id,
            "name": "Dr. Sarah Johnson",
            "npi": "1234567890",
            "specialty": "Family Medicine",
            "status": "Validated",
            "confidence": 0.87,
            "phone": "(555) 123-4567",
            "email": "sarah.johnson@example.com",
            "address": "123 Main St, New York, NY 10001",
            "hospital_affiliation": "General Hospital",
            "license_number": "MD123456",
            "board_certifications": ["Family Medicine", "Internal Medicine"],
            "last_updated": "2024-01-15 14:30:00"
        }
        
        # Display provider information
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Basic Information**")
            st.write(f"Name: {provider_data['name']}")
            st.write(f"NPI: {provider_data['npi']}")
            st.write(f"Specialty: {provider_data['specialty']}")
            st.write(f"Status: {provider_data['status']}")
            st.write(f"Confidence: {provider_data['confidence']:.2f}")
        
        with col2:
            st.write("**Contact Information**")
            st.write(f"Phone: {provider_data['phone']}")
            st.write(f"Email: {provider_data['email']}")
            st.write(f"Address: {provider_data['address']}")
            st.write(f"Hospital: {provider_data['hospital_affiliation']}")
            st.write(f"License: {provider_data['license_number']}")
        
        # Validation results
        st.subheader("🔍 Validation Results")
        
        validation_results = [
            {"field": "Name", "status": "Valid", "confidence": 0.95, "source": "NPI Registry"},
            {"field": "NPI", "status": "Valid", "confidence": 0.98, "source": "NPI Registry"},
            {"field": "Phone", "status": "Valid", "confidence": 0.89, "source": "Phone API"},
            {"field": "Email", "status": "Valid", "confidence": 0.76, "source": "Web Scraping"},
            {"field": "Address", "status": "Valid", "confidence": 0.92, "source": "Maps API"},
            {"field": "Specialty", "status": "Valid", "confidence": 0.88, "source": "NPI Registry"}
        ]
        
        for result in validation_results:
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.write(f"**{result['field']}**")
            
            with col2:
                if result['status'] == 'Valid':
                    st.write("✅ Valid")
                else:
                    st.write("❌ Invalid")
            
            with col3:
                st.write(f"{result['confidence']:.2f}")
            
            with col4:
                st.write(result['source'])
        
        # Action buttons
        st.subheader("🎯 Actions")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("✅ Approve", use_container_width=True):
                st.success("Provider approved!")
        
        with col2:
            if st.button("🚩 Flag", use_container_width=True):
                st.warning("Provider flagged for review")
        
        with col3:
            if st.button("✏️ Edit", use_container_width=True):
                st.info("Edit mode activated")
        
        with col4:
            if st.button("🔄 Re-validate", use_container_width=True):
                st.info("Re-validation queued")
    
    def render_validation_comparison(self, provider_id: str):
        """Render before/after comparison for a provider."""
        st.subheader("🔄 Validation Comparison")
        
        # Mock comparison data
        comparison_data = {
            "field": ["Name", "Phone", "Email", "Address", "Specialty"],
            "original": [
                "Dr. Sarah J. Johnson",
                "(555) 123-4567",
                "sarah.j@example.com",
                "123 Main Street, New York, NY",
                "Family Practice"
            ],
            "validated": [
                "Dr. Sarah Johnson",
                "(555) 123-4567",
                "sarah.johnson@example.com",
                "123 Main St, New York, NY 10001",
                "Family Medicine"
            ],
            "confidence": [0.95, 0.89, 0.76, 0.92, 0.88]
        }
        
        df = pd.DataFrame(comparison_data)
        
        # Display comparison table
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        # Changes summary
        st.subheader("📝 Changes Summary")
        
        changes = [
            "Name standardized (removed middle initial)",
            "Email domain corrected",
            "Address formatted and ZIP code added",
            "Specialty updated to standard taxonomy"
        ]
        
        for i, change in enumerate(changes, 1):
            st.write(f"{i}. {change}")
    
    def export_data(self, data: pd.DataFrame, format: str = "csv") -> bytes:
        """Export data in specified format."""
        if format == "csv":
            return data.to_csv(index=False).encode('utf-8')
        elif format == "json":
            return data.to_json(orient='records', indent=2).encode('utf-8')
        else:
            raise ValueError(f"Unsupported format: {format}")
