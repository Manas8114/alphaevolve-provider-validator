#!/usr/bin/env python3
"""
Healthcare Provider Validation System - Launcher Script
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def check_dependencies():
    """Check if required dependencies are installed."""
    try:
        import streamlit
        import pandas
        import sqlalchemy
        print("✅ Core dependencies found")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        return False

def install_dependencies():
    """Install required dependencies."""
    print("📦 Installing dependencies...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True, capture_output=True)
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def setup_environment():
    """Set up environment variables."""
    env_file = Path(".env")
    if not env_file.exists():
        print("🔧 Creating .env file...")
        env_content = """# Healthcare Provider Validation System - Environment Variables

# Database Configuration
DATABASE_URL=sqlite:///healthcare_validation.db
REDIS_URL=redis://localhost:6379/0

# API Keys (Replace with your actual keys)
OPENAI_API_KEY=your_openai_key_here
GOOGLE_MAPS_API_KEY=your_google_maps_key_here
TWILIO_ACCOUNT_SID=your_twilio_sid_here
TWILIO_AUTH_TOKEN=your_twilio_token_here

# System Configuration
LOG_LEVEL=INFO
MAX_RETRIES=3
TIMEOUT=30
MAX_CONCURRENT_TASKS=5

# Dashboard Configuration
DASHBOARD_PORT=8501
DASHBOARD_HOST=localhost
"""
        env_file.write_text(env_content)
        print("✅ .env file created")
    else:
        print("✅ .env file already exists")

def run_system_test():
    """Run the system test to verify everything is working."""
    print("🧪 Running system test...")
    try:
        result = subprocess.run([sys.executable, "test_system.py"], 
                              capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            print("✅ System test passed")
            return True
        else:
            print(f"❌ System test failed: {result.stderr}")
            return False
    except subprocess.TimeoutExpired:
        print("⏰ System test timed out")
        return False
    except Exception as e:
        print(f"❌ System test error: {e}")
        return False

def launch_dashboard():
    """Launch the Streamlit dashboard."""
    print("🚀 Launching Healthcare Provider Validation Dashboard...")
    print("📊 Dashboard will be available at: http://localhost:8501")
    print("🛑 Press Ctrl+C to stop the server")
    print("=" * 60)
    
    try:
        # Run Streamlit
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", 
            "src/dashboard/app.py",
            "--server.port", "8501",
            "--server.address", "localhost",
            "--server.headless", "false"
        ])
    except KeyboardInterrupt:
        print("\n🛑 Dashboard stopped by user")
    except Exception as e:
        print(f"❌ Error running dashboard: {e}")

def main():
    """Main launcher function."""
    print("🏥 Healthcare Provider Validation System")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not Path("src").exists():
        print("❌ Please run this script from the project root directory")
        sys.exit(1)
    
    # Check dependencies
    if not check_dependencies():
        print("📦 Installing missing dependencies...")
        if not install_dependencies():
            print("❌ Failed to install dependencies. Please install manually:")
            print("pip install -r requirements.txt")
            sys.exit(1)
    
    # Setup environment
    setup_environment()
    
    # Run system test
    if not run_system_test():
        print("⚠️  System test failed, but continuing with launch...")
    
    # Launch dashboard
    launch_dashboard()

if __name__ == "__main__":
    main()






