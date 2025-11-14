#!/usr/bin/env python3
"""
Healthcare Provider Validation System - Smart Launcher
Automatically detects configuration and runs accordingly.
"""

import os
import sys
import subprocess
import json
from pathlib import Path

def check_config():
    """Check current system configuration."""
    config_file = Path("system_config.json")
    if not config_file.exists():
        return {"mode": "mock", "apis": {}}
    
    with open(config_file, 'r') as f:
        return json.load(f)

def check_dependencies():
    """Check if required dependencies are installed."""
    try:
        import streamlit
        import pandas
        import sqlalchemy
        return True
    except ImportError:
        return False

def install_dependencies():
    """Install missing dependencies."""
    print("📦 Installing dependencies...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True, capture_output=True)
        return True
    except subprocess.CalledProcessError:
        return False

def run_system_test():
    """Run system test to verify functionality."""
    print("🧪 Running system test...")
    try:
        result = subprocess.run([sys.executable, "test_system.py"], 
                              capture_output=True, text=True, timeout=30)
        return result.returncode == 0
    except:
        return False

def launch_dashboard():
    """Launch the Streamlit dashboard."""
    config = check_config()
    mode = config.get("mode", "mock")
    
    print(f"🚀 Launching Healthcare Provider Validation System")
    print(f"📊 Mode: {mode.upper()}")
    print(f"🌐 Dashboard: http://localhost:8501")
    print("=" * 50)
    
    if mode == "mock":
        print("🎭 Running in MOCK mode - No external API calls")
        print("   • Simulated responses")
        print("   • Realistic delays")
        print("   • Perfect for development")
    else:
        print("🌐 Running in API mode - Real external API calls")
        print("   • Live data validation")
        print("   • Requires valid API keys")
        print("   • Production functionality")
    
    print("\n🛑 Press Ctrl+C to stop the server")
    print("=" * 50)
    
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", 
            "src/dashboard/app.py",
            "--server.port", "8501",
            "--server.address", "localhost"
        ])
    except KeyboardInterrupt:
        print("\n🛑 System stopped by user")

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
            print("❌ Failed to install dependencies")
            sys.exit(1)
    
    # Run system test
    if not run_system_test():
        print("⚠️  System test failed, but continuing...")
    
    # Launch dashboard
    launch_dashboard()

if __name__ == "__main__":
    main()






