"""FastAPI server for AI Coding Agent."""

import asyncio
import sys
from pathlib import Path
from typing import AsyncGenerator, Dict, List, Optional

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse

from agent import CodingAgent
from knowledge.retriever import CodeRetriever
from utils import get_logger, settings

logger = get_logger(__name__)

# Create FastAPI app
app = FastAPI(
    title="AI Coding Agent API",
    description="REST API for autonomous AI coding assistant",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global agent instance
agent = CodingAgent()
retriever = CodeRetriever()


# Request/Response models
class ChatRequest(BaseModel):
    """Chat request model."""

    message: str
    use_rag: bool = True
    stream: bool = False


class ChatResponse(BaseModel):
    """Chat response model."""

    response: str
    success: bool
    error: Optional[str] = None


class AutonomousRequest(BaseModel):
    """Autonomous task request."""

    task: str
    max_iterations: Optional[int] = None


class AutonomousResponse(BaseModel):
    """Autonomous task response."""

    success: bool
    task: str
    task_type: str
    plan: List[str]
    steps_completed: int
    final_answer: str
    error: Optional[str] = None


class SearchRequest(BaseModel):
    """Code search request."""

    query: str
    n_results: int = 5


class IndexRequest(BaseModel):
    """Repository indexing request."""

    path: Optional[str] = None
    force_reindex: bool = False


# Health check
@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "AI Coding Agent API",
        "version": "1.0.0",
        "status": "running",
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    try:
        # Check agent
        agent_status = "ok" if agent else "error"

        # Check RAG
        rag_stats = retriever.get_stats()
        rag_status = rag_stats.get("status", "unknown")

        # Check model
        model_info = agent.router.get_active_model_info()

        return {
            "status": "healthy",
            "agent": agent_status,
            "rag": rag_status,
            "indexed_chunks": rag_stats.get("total_chunks", 0),
            "local_model": model_info["local_model"]["name"],
            "claude_available": model_info["claude_available"],
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Chat endpoints
@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Chat with the agent."""
    try:
        if request.stream:
            raise HTTPException(
                status_code=400, detail="Use /chat/stream for streaming responses"
            )

        logger.info(f"Chat request: {request.message[:50]}... (RAG: {request.use_rag})")
        response = await agent.chat(request.message, use_rag=request.use_rag)
        logger.info(f"Chat response: {response[:50]}...")

        return ChatResponse(response=response, success=True)

    except Exception as e:
        logger.error(f"Chat failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    """Stream chat response."""

    async def generate() -> AsyncGenerator[str, None]:
        try:
            # Get context if RAG enabled
            context = ""
            if request.use_rag:
                context = retriever.get_context_for_query(request.message, max_tokens=2000)

            system_prompt = "You are an expert AI coding assistant."
            if context:
                system_prompt += f"\n\nRelevant code:\n{context}"

            # Stream response
            async for chunk in agent.router.stream(request.message, system_prompt=system_prompt):
                yield f"data: {chunk}\n\n"

            yield "data: [DONE]\n\n"

        except Exception as e:
            logger.error(f"Stream failed: {e}")
            yield f"data: Error: {str(e)}\n\n"

    return EventSourceResponse(generate())


# Autonomous task endpoints
@app.post("/autonomous", response_model=AutonomousResponse)
async def autonomous_task(request: AutonomousRequest):
    """Execute autonomous task."""
    try:
        result = await agent.run(request.task)

        return AutonomousResponse(
            success=result["success"],
            task=result["task"],
            task_type=result.get("task_type", "unknown"),
            plan=result.get("plan", []),
            steps_completed=result.get("steps_completed", 0),
            final_answer=result.get("final_answer", ""),
            error=result.get("error"),
        )

    except Exception as e:
        logger.error(f"Autonomous task failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/autonomous/stream")
async def autonomous_stream(request: AutonomousRequest):
    """Stream autonomous task execution."""

    async def generate() -> AsyncGenerator[str, None]:
        try:
            # Send initial status
            yield f"data: {{'status': 'started', 'task': '{request.task}'}}\n\n"

            # Execute task (simplified - in production, stream each step)
            result = await agent.run(request.task)

            # Send plan
            import json

            yield f"data: {json.dumps({'status': 'plan', 'plan': result.get('plan', [])})}\n\n"

            # Send final result
            yield f"data: {json.dumps({'status': 'complete', 'result': result})}\n\n"

            yield "data: [DONE]\n\n"

        except Exception as e:
            logger.error(f"Autonomous stream failed: {e}")
            yield f"data: {{'status': 'error', 'error': '{str(e)}'}}\n\n"

    return EventSourceResponse(generate())


# Code search endpoints
@app.post("/search")
async def search_code(request: SearchRequest):
    """Search code in repository."""
    try:
        results = retriever.search(request.query, n_results=request.n_results)

        return {
            "success": True,
            "query": request.query,
            "results": results,
            "count": len(results),
        }

    except Exception as e:
        logger.error(f"Search failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Repository endpoints
@app.post("/index")
async def index_repository(request: IndexRequest):
    """Index repository for RAG."""
    try:
        from knowledge.indexer import RepositoryIndexer
        from pathlib import Path

        path = Path(request.path) if request.path else settings.workspace_root
        indexer = RepositoryIndexer(path)

        stats = indexer.index_repository(force_reindex=request.force_reindex)

        return {
            "success": True,
            "stats": stats,
        }

    except Exception as e:
        logger.error(f"Indexing failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/index/stats")
async def index_stats():
    """Get indexing statistics."""
    try:
        stats = retriever.get_stats()
        return {"success": True, "stats": stats}

    except Exception as e:
        logger.error(f"Failed to get stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# WebSocket endpoint
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time communication."""
    await websocket.accept()
    logger.info("WebSocket connection established")

    try:
        while True:
            # Receive message
            data = await websocket.receive_json()
            message_type = data.get("type")

            if message_type == "chat":
                # Handle chat message
                message = data.get("message", "")
                use_rag = data.get("use_rag", True)

                # Send typing indicator
                await websocket.send_json({"type": "typing", "status": True})

                # Get response
                response = await agent.chat(message, use_rag=use_rag)

                # Send response
                await websocket.send_json(
                    {"type": "message", "content": response, "success": True}
                )

            elif message_type == "autonomous":
                # Handle autonomous task
                task = data.get("task", "")

                # Send status
                await websocket.send_json({"type": "status", "message": "Starting task..."})

                # Execute task
                result = await agent.run(task)

                # Send result
                await websocket.send_json({"type": "result", "data": result})

            elif message_type == "ping":
                # Respond to ping
                await websocket.send_json({"type": "pong"})

    except WebSocketDisconnect:
        logger.info("WebSocket connection closed")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        await websocket.send_json({"type": "error", "message": str(e)})


# Model info endpoint
@app.get("/model/info")
async def model_info():
    """Get model information."""
    try:
        info = agent.router.get_active_model_info()
        return {"success": True, "info": info}

    except Exception as e:
        logger.error(f"Failed to get model info: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host=settings.api_host,
        port=settings.api_port,
        log_level=settings.log_level.lower(),
    )
