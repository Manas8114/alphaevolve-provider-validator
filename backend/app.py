"""
FastAPI Backend Server for Healthcare Provider Validation System
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import socketio
import asyncio
import json
import os
import sys
import io
from datetime import datetime
from typing import List, Dict, Any, Optional
import uuid
import pandas as pd
from pydantic import BaseModel

# Add the project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

# Import the existing system components
from src.agents.master_orchestrator import MasterOrchestrator
from src.agents.data_validator import DataValidator
from src.agents.enrichment_agent import EnrichmentAgent
from src.agents.qa_agent import QAAgent
from src.agents.directory_manager import DirectoryManager
from src.core.models import Provider, ValidationResult, Address, ContactInfo
from src.core.enums import ValidationStatus, ValidationField, ConfidenceLevel
from src.scoring.confidence_engine import ConfidenceEngine
from src.scoring.reliability_tracker import ReliabilityTracker

# Initialize FastAPI app
app = FastAPI(
    title="Healthcare Provider Validation API",
    description="AI-powered healthcare provider data validation system",
    version="1.0.0"
)

# Initialize SocketIO
sio = socketio.AsyncServer(cors_allowed_origins=["http://localhost:3000", "http://localhost:5173", "http://localhost:8501"])
socket_app = socketio.ASGIApp(sio, app)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://localhost:8501"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
validation_runs = {}
active_agents = {}
system_metrics = {
    "totalProviders": 0,
    "validatedProviders": 0,
    "flaggedProviders": 0,
    "averageConfidence": 0.0,
    "processingSpeed": 0.0,
    "accuracy": 0.0,
    "uptime": 99.8
}

# Pydantic models for API
class ValidationRequest(BaseModel):
    providers: List[Dict[str, Any]]
    options: Dict[str, Any]

class ValidationResponse(BaseModel):
    runId: str
    status: str
    message: str

class ProviderData(BaseModel):
    id: str
    name: str
    npi: str
    specialty: str
    address: Dict[str, str]
    contact: Dict[str, str]
    confidence: float
    status: str
    validationResults: List[Dict[str, Any]]

class MetricsData(BaseModel):
    totalProviders: int
    validatedProviders: int
    flaggedProviders: int
    averageConfidence: float
    processingSpeed: float
    accuracy: float
    uptime: float

# Initialize agents
master_orchestrator = MasterOrchestrator()
data_validator = DataValidator()
enrichment_agent = EnrichmentAgent()
qa_agent = QAAgent()
directory_manager = DirectoryManager()
confidence_engine = ConfidenceEngine()
reliability_tracker = ReliabilityTracker()

# WebSocket events
@sio.event
async def connect(sid, environ):
    print(f"Client {sid} connected")
    await sio.emit("connected", {"message": "Connected to validation system"}, room=sid)

@sio.event
async def disconnect(sid):
    print(f"Client {sid} disconnected")

@sio.event
async def start_validation(sid, data):
    """Handle validation start request"""
    run_id = str(uuid.uuid4())
    validation_runs[run_id] = {
        "id": run_id,
        "status": "running",
        "startTime": datetime.now().isoformat(),
        "endTime": None,
        "progress": 0,
        "estimatedTimeRemaining": 0,
        "agents": [],
        "metrics": system_metrics.copy()
    }
    
    await sio.emit("validation_started", {"runId": run_id, "status": "running"}, room=sid)
    
    # Start background validation and don't wait for it
    task = asyncio.create_task(run_validation(run_id, data))
    # Don't block on the task, but log if it fails
    task.add_done_callback(lambda t: t.exception() if not t.cancelled() else None)
    
    return {"runId": run_id, "status": "started"}

@sio.on('pause_validation')
async def pause_validation(sid, data):
    """Handle validation pause request"""
    run_id = data.get("runId")
    if run_id in validation_runs:
        validation_runs[run_id]["status"] = "paused"
        await sio.emit("validation_paused", {"runId": run_id})
    return {"status": "paused"}

@sio.on('resume_validation')
async def resume_validation(sid, data):
    """Handle validation resume request"""
    run_id = data.get("runId")
    if run_id in validation_runs:
        validation_runs[run_id]["status"] = "running"
        await sio.emit("validation_resumed", {"runId": run_id})
    return {"status": "resumed"}

@sio.on('stop_validation')
async def stop_validation(sid, data):
    """Handle validation stop request"""
    run_id = data.get("runId")
    if run_id in validation_runs:
        validation_runs[run_id]["status"] = "stopped"
        await sio.emit("validation_stopped", {"runId": run_id})
    return {"status": "stopped"}

@sio.on('request_metrics')
async def request_metrics(sid):
    """Handle metrics request"""
    await sio.emit("metrics_update", {"metrics": system_metrics}, room=sid)

async def run_validation(run_id: str, data: Dict[str, Any]):
    """Run validation in background"""
    try:
        if run_id not in validation_runs:
            return
        
        run_data = validation_runs[run_id]
        providers = data.get("providers", [])
        
        # Initialize agents
        agents = [
            {"id": "master", "name": "Master Orchestrator", "status": "running", "progress": 0},
            {"id": "validator", "name": "Data Validator", "status": "idle", "progress": 0},
            {"id": "enrichment", "name": "Enrichment Agent", "status": "idle", "progress": 0},
            {"id": "qa", "name": "QA Agent", "status": "idle", "progress": 0},
            {"id": "directory", "name": "Directory Manager", "status": "idle", "progress": 0}
        ]
        
        run_data["agents"] = agents
        await sio.emit("agent_status_update", {"agents": agents})
        
        # Simulate validation process
        total_providers = len(providers)
        for i, provider_data in enumerate(providers):
            if run_data["status"] != "running":
                break
                
            # Update progress
            progress = (i + 1) / total_providers * 100
            run_data["progress"] = progress
            
            # Simulate agent work
            for agent in agents:
                if agent["id"] != "master":
                    agent["status"] = "running"
                    agent["progress"] = progress
                    await sio.emit("agent_status_update", {"agentId": agent["id"], "status": "running", "progress": progress})
            
            # Simulate validation result
            validated_provider = {
                "id": str(uuid.uuid4()),
                "name": provider_data.get("name", "Unknown"),
                "npi": provider_data.get("npi", ""),
                "specialty": provider_data.get("specialty", ""),
                "city": provider_data.get("city", ""),
                "state": provider_data.get("state", ""),
                "confidence": 0.85 + (i % 15) * 0.01,  # Mock confidence
                "status": "valid" if i % 10 != 0 else "flagged",
                "lastUpdated": datetime.now().isoformat(),
                "validationResults": []
            }
            
            await sio.emit("provider_validated", {"provider": validated_provider})
            
            # Update metrics
            system_metrics["totalProviders"] += 1
            if validated_provider["status"] == "valid":
                system_metrics["validatedProviders"] += 1
            else:
                system_metrics["flaggedProviders"] += 1
            
            # Update average confidence
            total_conf = system_metrics["averageConfidence"] * (system_metrics["totalProviders"] - 1) + validated_provider["confidence"]
            system_metrics["averageConfidence"] = total_conf / system_metrics["totalProviders"]
            
            await sio.emit("metrics_update", {"metrics": system_metrics})
            
            # Simulate processing time
            await asyncio.sleep(0.5)
        
        # Complete validation
        run_data["status"] = "completed"
        run_data["endTime"] = datetime.now().isoformat()
        run_data["progress"] = 100
        
        for agent in agents:
            agent["status"] = "completed"
            agent["progress"] = 100
        
        await sio.emit("validation_completed", {"runId": run_id, "status": "completed"})
        await sio.emit("agent_status_update", {"agents": agents})
        
    except Exception as e:
        if run_id in validation_runs:
            validation_runs[run_id]["status"] = "failed"
        await sio.emit("validation_failed", {"runId": run_id, "error": str(e)})
    finally:
        # Clean up old validation runs to prevent memory leak
        await cleanup_old_validation_runs()

async def cleanup_old_validation_runs():
    """Clean up validation runs older than 1 hour."""
    try:
        now = datetime.now()
        old_runs = []
        
        for run_id, run_data in list(validation_runs.items()):
            start_time_str = run_data.get("startTime")
            if start_time_str:
                start_time = datetime.fromisoformat(start_time_str)
                age_seconds = (now - start_time).total_seconds()
                
                # Remove runs older than 1 hour
                if age_seconds > 3600:
                    old_runs.append(run_id)
        
        for run_id in old_runs:
            validation_runs.pop(run_id, None)
        
        if old_runs:
            print(f"Cleaned up {len(old_runs)} old validation runs")
    except Exception as e:
        print(f"Error cleaning up validation runs: {e}")

# API Routes
@app.get("/")
async def root():
    return {"message": "Healthcare Provider Validation API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

@app.post("/api/validation/start", response_model=ValidationResponse)
async def start_validation(request: ValidationRequest):
    """Start a new validation run"""
    run_id = str(uuid.uuid4())
    validation_runs[run_id] = {
        "id": run_id,
        "status": "running",
        "startTime": datetime.now().isoformat(),
        "endTime": None,
        "progress": 0,
        "estimatedTimeRemaining": 0,
        "agents": [],
        "metrics": system_metrics.copy()
    }
    
    # Start background validation
    asyncio.create_task(run_validation(run_id, request.dict()))
    
    return ValidationResponse(
        runId=run_id,
        status="started",
        message="Validation started successfully"
    )

@app.get("/api/validation/{run_id}/status")
async def get_validation_status(run_id: str):
    """Get validation status"""
    if run_id not in validation_runs:
        raise HTTPException(status_code=404, detail="Validation run not found")
    
    return validation_runs[run_id]

@app.post("/api/validation/{run_id}/pause")
async def pause_validation(run_id: str):
    """Pause validation"""
    if run_id not in validation_runs:
        raise HTTPException(status_code=404, detail="Validation run not found")
    
    validation_runs[run_id]["status"] = "paused"
    return {"status": "paused"}

@app.post("/api/validation/{run_id}/resume")
async def resume_validation(run_id: str):
    """Resume validation"""
    if run_id not in validation_runs:
        raise HTTPException(status_code=404, detail="Validation run not found")
    
    validation_runs[run_id]["status"] = "running"
    return {"status": "resumed"}

@app.post("/api/validation/{run_id}/stop")
async def stop_validation(run_id: str):
    """Stop validation"""
    if run_id not in validation_runs:
        raise HTTPException(status_code=404, detail="Validation run not found")
    
    validation_runs[run_id]["status"] = "stopped"
    return {"status": "stopped"}

@app.get("/api/providers")
async def get_providers(
    status: Optional[str] = None,
    page: int = 1,
    limit: int = 100,
    search: Optional[str] = None
):
    """Get providers with filtering and pagination"""
    # Mock data for demonstration
    providers = [
        {
            "id": "1",
            "name": "Dr. John Smith",
            "npi": "1234567890",
            "specialty": "Cardiology",
            "city": "New York",
            "state": "NY",
            "confidence": 0.95,
            "status": "valid",
            "lastUpdated": datetime.now().isoformat(),
            "validationResults": []
        },
        {
            "id": "2",
            "name": "Dr. Jane Doe",
            "npi": "0987654321",
            "specialty": "Dermatology",
            "city": "Los Angeles",
            "state": "CA",
            "confidence": 0.78,
            "status": "flagged",
            "lastUpdated": datetime.now().isoformat(),
            "validationResults": []
        }
    ]
    
    # Apply filters
    if status:
        providers = [p for p in providers if p["status"] == status]
    
    if search:
        providers = [p for p in providers if search.lower() in p["name"].lower() or search in p["npi"]]
    
    # Apply pagination
    start = (page - 1) * limit
    end = start + limit
    paginated_providers = providers[start:end]
    
    return {
        "providers": paginated_providers,
        "total": len(providers),
        "page": page,
        "limit": limit
    }

@app.get("/api/providers/{provider_id}")
async def get_provider(provider_id: str):
    """Get specific provider details"""
    # Mock data
    return {
        "id": provider_id,
        "name": "Dr. John Smith",
        "npi": "1234567890",
        "specialty": "Cardiology",
        "address": {
            "street": "123 Main St",
            "city": "New York",
            "state": "NY",
            "zip": "10001"
        },
        "contact": {
            "phone": "(555) 123-4567",
            "email": "john@example.com",
            "website": "https://example.com"
        },
        "confidence": 0.95,
        "status": "valid",
        "validationResults": []
    }

@app.get("/api/metrics", response_model=MetricsData)
async def get_metrics():
    """Get system metrics"""
    return MetricsData(**system_metrics)

@app.get("/api/validation/history")
async def get_validation_history(
    page: int = 1,
    limit: int = 100,
    startDate: Optional[str] = None,
    endDate: Optional[str] = None
):
    """Get validation history"""
    # Mock data
    history = [
        {
            "id": "1",
            "startTime": "2024-01-15T10:00:00Z",
            "endTime": "2024-01-15T10:30:00Z",
            "status": "completed",
            "totalProviders": 100,
            "validatedProviders": 95,
            "flaggedProviders": 5
        }
    ]
    
    return {
        "history": history,
        "total": len(history),
        "page": page,
        "limit": limit
    }

@app.get("/api/validation/{run_id}/report")
async def download_report(run_id: str, format: str = "json"):
    """Download validation report"""
    if run_id not in validation_runs:
        raise HTTPException(status_code=404, detail="Validation run not found")
    
    # Mock report generation
    report_data = {
        "runId": run_id,
        "status": "completed",
        "totalProviders": 100,
        "validatedProviders": 95,
        "flaggedProviders": 5,
        "averageConfidence": 0.87,
        "generatedAt": datetime.now().isoformat()
    }
    
    if format == "json":
        return JSONResponse(content=report_data)
    else:
        # For other formats, return a mock file
        return {"message": f"Report in {format} format would be generated here"}

@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload provider data file"""
    if not file.filename.endswith(('.csv', '.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="File must be CSV or Excel format")
    
    # Read file content
    content = await file.read()
    
    if file.filename.endswith('.csv'):
        df = pd.read_csv(io.StringIO(content.decode('utf-8')))
    else:
        df = pd.read_excel(io.BytesIO(content))
    
    # Process file and return preview
    preview_data = df.head(10).to_dict('records')
    
    return {
        "filename": file.filename,
        "size": len(content),
        "rows": len(df),
        "columns": list(df.columns),
        "preview": preview_data
    }

@app.get("/api/system/status")
async def get_system_status():
    """Get system status"""
    return {
        "status": "healthy",
        "agents": {
            "master_orchestrator": "running",
            "data_validator": "idle",
            "enrichment_agent": "idle",
            "qa_agent": "idle",
            "directory_manager": "idle"
        },
        "database": "connected",
        "redis": "connected",
        "uptime": "99.8%"
    }

@app.get("/api/agents/status")
async def get_agent_status():
    """Get agent status"""
    return {
        "agents": [
            {
                "id": "master",
                "name": "Master Orchestrator",
                "status": "running",
                "progress": 75,
                "lastActivity": datetime.now().isoformat(),
                "metrics": {
                    "processed": 100,
                    "successful": 95,
                    "failed": 5,
                    "avgTime": 2.3
                }
            },
            {
                "id": "validator",
                "name": "Data Validator",
                "status": "idle",
                "progress": 0,
                "lastActivity": datetime.now().isoformat(),
                "metrics": {
                    "processed": 0,
                    "successful": 0,
                    "failed": 0,
                    "avgTime": 0
                }
            }
        ]
    }

@app.put("/api/settings")
async def update_settings(settings: Dict[str, Any]):
    """Update system settings"""
    # Mock settings update
    return {"message": "Settings updated successfully"}

@app.get("/api/settings")
async def get_settings():
    """Get system settings"""
    return {
        "validation": {
            "confidence_threshold": 0.8,
            "max_retries": 3,
            "timeout": 30
        },
        "api": {
            "rate_limit": 60,
            "concurrent_requests": 10
        },
        "notifications": {
            "email": True,
            "webhook": False
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(socket_app, host="0.0.0.0", port=8000)
