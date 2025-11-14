"""
FastAPI Gateway - Alpha Evolve v2.0 Backend API
"""

import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import uvicorn

from ..agents.evolve_agent import EvolveAgent
from ..agents.recovery_agent import RecoveryAgent
from ..services.memory_service import get_memory_service
from ..services.graph_service import get_graph_service
from ..services.llm_explainer import get_llm_explainer
from ..services.free_api_validators import get_free_validators
from ..utils.logger import get_logger


# Pydantic models
class ProviderData(BaseModel):
    """Provider data model."""
    id: Optional[str] = None
    name: str
    npi: str
    specialty: Optional[str] = None
    credentials: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    hospital_affiliation: Optional[str] = None
    state: Optional[str] = None


class ValidationRequest(BaseModel):
    """Validation request model."""
    providers: List[ProviderData]
    options: Optional[Dict[str, Any]] = Field(default_factory=dict)


class QuestionRequest(BaseModel):
    """Question request for LLM explainer."""
    question: str
    context: Optional[Dict[str, Any]] = Field(default_factory=dict)


class GraphQueryRequest(BaseModel):
    """Graph query request."""
    query_type: str
    parameters: Dict[str, Any]


# Initialize FastAPI app
app = FastAPI(
    title="Alpha Evolve v2.0 API",
    description="Healthcare Provider Data Validation System - FOSS Edition",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Logger
logger = get_logger("fastapi_gateway")

# Initialize services
evolve_agent: Optional[EvolveAgent] = None
recovery_agent: Optional[RecoveryAgent] = None
memory_service = None
graph_service = None
llm_explainer = None
validators = None

# WebSocket connections
active_connections: List[WebSocket] = []


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    global evolve_agent, recovery_agent, memory_service, graph_service, llm_explainer, validators
    
    logger.info("Initializing Alpha Evolve v2.0 services...")
    
    try:
        evolve_agent = EvolveAgent()
        recovery_agent = RecoveryAgent()
        memory_service = get_memory_service()
        graph_service = get_graph_service()
        llm_explainer = get_llm_explainer()
        validators = get_free_validators()
        
        logger.info("✅ All services initialized successfully")
    except Exception as e:
        logger.error(f"Error initializing services: {e}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Shutting down Alpha Evolve v2.0...")
    
    # Close all WebSocket connections
    for connection in list(active_connections):
        try:
            await connection.close()
        except Exception as e:
            logger.debug(f"Error closing WebSocket: {e}")
    
    active_connections.clear()
    
    # Cleanup services
    if evolve_agent:
        try:
            await evolve_agent.cleanup()
        except Exception as e:
            logger.error(f"Error cleaning up evolve agent: {e}")
    
    if recovery_agent:
        try:
            await recovery_agent.cleanup()
        except Exception as e:
            logger.error(f"Error cleaning up recovery agent: {e}")


# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": "2.0.0",
        "timestamp": datetime.utcnow().isoformat(),
        "services": {
            "evolve_agent": evolve_agent is not None,
            "recovery_agent": recovery_agent is not None,
            "memory_service": memory_service is not None,
            "graph_service": graph_service is not None,
            "llm_explainer": llm_explainer is not None,
            "validators": validators is not None
        }
    }


# System status
@app.get("/api/v1/status")
async def get_system_status():
    """Get detailed system status."""
    try:
        status = {
            "timestamp": datetime.utcnow().isoformat(),
            "evolve_agent": evolve_agent.get_strategy() if evolve_agent else {},
            "recovery_stats": recovery_agent.get_recovery_stats() if recovery_agent else {},
            "memory_stats": memory_service.get_memory_stats() if memory_service else {},
            "graph_stats": graph_service.get_graph_stats() if graph_service else {},
            "llm_status": llm_explainer.get_status() if llm_explainer else {},
            "validators_status": validators.get_status() if validators else {}
        }
        return status
    except Exception as e:
        logger.error(f"Error getting system status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Validation endpoints
@app.post("/api/v1/validate")
async def validate_providers(request: ValidationRequest, background_tasks: BackgroundTasks):
    """
    Validate providers.
    
    Args:
        request: Validation request with provider data
        background_tasks: FastAPI background tasks
        
    Returns:
        Validation results
    """
    try:
        results = []
        
        for provider in request.providers:
            # Validate using free APIs
            validation_result = {
                "provider_id": provider.id or f"temp_{datetime.utcnow().timestamp()}",
                "name": provider.name,
                "npi": provider.npi,
                "validations": {}
            }
            
            # Phone validation
            if provider.phone and validators:
                phone_result = await validators.validate_phone(provider.phone)
                validation_result["validations"]["phone"] = phone_result
            
            # Email validation
            if provider.email and validators:
                email_result = await validators.validate_email(provider.email)
                validation_result["validations"]["email"] = email_result
            
            # Address geocoding
            if provider.address and validators:
                geo_result = await validators.geocode_address(provider.address)
                validation_result["validations"]["address"] = geo_result
            
            # Store in memory
            if memory_service:
                background_tasks.add_task(
                    memory_service.store_validation_memory,
                    validation_result["provider_id"],
                    provider.dict(),
                    validation_result
                )
            
            # Add to graph
            if graph_service:
                background_tasks.add_task(
                    graph_service.add_provider,
                    validation_result["provider_id"],
                    provider.dict()
                )
            
            results.append(validation_result)
        
        # Broadcast to WebSocket clients
        await broadcast_message({
            "type": "validation_complete",
            "count": len(results),
            "timestamp": datetime.utcnow().isoformat()
        })
        
        return {"results": results, "count": len(results)}
    
    except Exception as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Evolution endpoints
@app.get("/api/v1/evolve/strategy")
async def get_evolution_strategy():
    """Get current evolution strategy."""
    if not evolve_agent:
        raise HTTPException(status_code=503, detail="Evolve agent not initialized")
    
    return evolve_agent.get_strategy()


@app.get("/api/v1/evolve/history")
async def get_evolution_history(limit: int = 10):
    """Get evolution history."""
    if not evolve_agent:
        raise HTTPException(status_code=503, detail="Evolve agent not initialized")
    
    history = evolve_agent.get_evolution_history(limit)
    return {"history": history, "count": len(history)}


@app.get("/api/v1/evolve/trend")
async def get_performance_trend():
    """Get performance trend."""
    if not evolve_agent:
        raise HTTPException(status_code=503, detail="Evolve agent not initialized")
    
    trend = evolve_agent.get_performance_trend()
    return trend


# Recovery endpoints
@app.get("/api/v1/recovery/stats")
async def get_recovery_stats():
    """Get recovery statistics."""
    if not recovery_agent:
        raise HTTPException(status_code=503, detail="Recovery agent not initialized")
    
    return recovery_agent.get_recovery_stats()


@app.get("/api/v1/recovery/health")
async def get_health_status():
    """Get system health status."""
    if not recovery_agent:
        raise HTTPException(status_code=503, detail="Recovery agent not initialized")
    
    return recovery_agent.get_health_status()


# Memory endpoints
@app.post("/api/v1/memory/similar")
async def find_similar_providers(provider: ProviderData, top_k: int = 5):
    """Find similar providers from memory."""
    if not memory_service:
        raise HTTPException(status_code=503, detail="Memory service not initialized")
    
    similar = await memory_service.recall_similar_providers(provider.dict(), top_k)
    return {"similar_providers": similar, "count": len(similar)}


@app.post("/api/v1/memory/insights")
async def get_validation_insights(provider: ProviderData):
    """Get validation insights for provider."""
    if not memory_service:
        raise HTTPException(status_code=503, detail="Memory service not initialized")
    
    insights = await memory_service.get_validation_insights(provider.dict())
    return insights


# Graph endpoints
@app.post("/api/v1/graph/query")
async def query_graph(request: GraphQueryRequest):
    """Execute graph query."""
    if not graph_service:
        raise HTTPException(status_code=503, detail="Graph service not initialized")
    
    results = await graph_service.query_graph(request.query_type, request.parameters)
    return {"results": results, "count": len(results)}


@app.get("/api/v1/graph/duplicates")
async def find_duplicates(threshold: float = 0.8):
    """Find duplicate providers."""
    if not graph_service:
        raise HTTPException(status_code=503, detail="Graph service not initialized")
    
    duplicates = await graph_service.find_duplicate_providers(threshold)
    return {"duplicates": duplicates, "count": len(duplicates)}


@app.get("/api/v1/graph/network/{provider_id}")
async def get_provider_network(provider_id: str, depth: int = 2):
    """Get provider network."""
    if not graph_service:
        raise HTTPException(status_code=503, detail="Graph service not initialized")
    
    network = await graph_service.get_provider_network(provider_id, depth)
    return network


# LLM Explainer endpoints
@app.post("/api/v1/explain/validation")
async def explain_validation(provider: ProviderData, validation_results: Dict[str, Any]):
    """Get explanation for validation results."""
    if not llm_explainer:
        raise HTTPException(status_code=503, detail="LLM explainer not initialized")
    
    explanation = await llm_explainer.explain_validation_result(
        provider.dict(),
        validation_results
    )
    return {"explanation": explanation}


@app.post("/api/v1/explain/question")
async def answer_question(request: QuestionRequest):
    """Answer question about validation."""
    if not llm_explainer:
        raise HTTPException(status_code=503, detail="LLM explainer not initialized")
    
    answer = await llm_explainer.answer_question(request.question, request.context)
    return {"answer": answer}


@app.post("/api/v1/explain/anomalies")
async def summarize_anomalies(anomalies: List[Dict[str, Any]]):
    """Summarize anomalies."""
    if not llm_explainer:
        raise HTTPException(status_code=503, detail="LLM explainer not initialized")
    
    summary = await llm_explainer.summarize_anomalies(anomalies)
    return {"summary": summary}


# Validators endpoints
@app.post("/api/v1/validate/phone")
async def validate_phone(phone: str, country_code: str = "US"):
    """Validate phone number."""
    if not validators:
        raise HTTPException(status_code=503, detail="Validators not initialized")
    
    result = await validators.validate_phone(phone, country_code)
    return result


@app.post("/api/v1/validate/email")
async def validate_email(email: str):
    """Validate email address."""
    if not validators:
        raise HTTPException(status_code=503, detail="Validators not initialized")
    
    result = await validators.validate_email(email)
    return result


@app.post("/api/v1/validate/address")
async def geocode_address(address: str):
    """Geocode and validate address."""
    if not validators:
        raise HTTPException(status_code=503, detail="Validators not initialized")
    
    result = await validators.geocode_address(address)
    return result


# WebSocket endpoint
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates."""
    await websocket.accept()
    active_connections.append(websocket)
    
    try:
        while True:
            # Keep connection alive and check for messages
            try:
                # Wait for message with timeout to detect disconnection
                await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
            except asyncio.TimeoutError:
                # Send ping to keep connection alive
                try:
                    await websocket.send_json({"type": "ping"})
                except Exception:
                    break
    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        # Always remove connection on exit
        if websocket in active_connections:
            active_connections.remove(websocket)


async def broadcast_message(message: Dict[str, Any]):
    """Broadcast message to all WebSocket clients."""
    dead_connections = []
    
    for connection in active_connections:
        try:
            await connection.send_json(message)
        except Exception as e:
            logger.debug(f"Failed to send message to WebSocket client: {e}")
            dead_connections.append(connection)
    
    # Remove dead connections
    for connection in dead_connections:
        if connection in active_connections:
            active_connections.remove(connection)


# Run server
def start_server(host: str = "0.0.0.0", port: int = 8000):
    """Start FastAPI server."""
    uvicorn.run(app, host=host, port=port, log_level="info")


if __name__ == "__main__":
    start_server()


