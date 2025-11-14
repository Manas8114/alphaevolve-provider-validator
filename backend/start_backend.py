#!/usr/bin/env python3
"""
Start the FastAPI backend server for Healthcare Provider Validation System
"""

import uvicorn
import os
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

if __name__ == "__main__":
    # Set environment variables
    os.environ.setdefault("PYTHONPATH", str(project_root))
    
    # Start the server
    uvicorn.run(
        "backend.app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        reload_dirs=[str(project_root)],
        log_level="info"
    )
