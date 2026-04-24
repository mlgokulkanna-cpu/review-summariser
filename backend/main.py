"""
FastAPI Backend for Business Intelligence Summarizer
======================================================
Multi-agent system (Researcher, Analyst, Knowledge Manager) without ADK.
RESTful API for business review analysis and intelligence gathering.
"""

import os
import json
from fastapi import FastAPI, HTTPException, File, UploadFile, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv

# Import agent logic
from agents.orchestrator import Orchestrator

load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Business Intelligence Summarizer API",
    description="Multi-agent system for business review analysis",
    version="1.0.0"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize orchestrator
orchestrator = Orchestrator()

# ---------------------------------------------------------------------------
# Pydantic Models for Request/Response
# ---------------------------------------------------------------------------

class BusinessQuery(BaseModel):
    """Request model for business intelligence query."""
    business_name: str
    location: str = None
    category: str = None
    aspect: str = None

class KnowledgeBaseQuery(BaseModel):
    """Request model for knowledge base operations."""
    operation: str  # "build", "search", "add"
    query: str = None
    text: str = None
    source: str = "manual_input"
    corpus_path: str = "data/"

# ---------------------------------------------------------------------------
# Health & Info Endpoints
# ---------------------------------------------------------------------------

@app.get("/")
async def root():
    """Welcome message and API info."""
    return {
        "service": "Business Intelligence Summarizer",
        "version": "1.0.0",
        "endpoints": {
            "docs": "/docs",
            "health": "/health",
            "analyze": "/api/analyze",
            "knowledge": "/api/knowledge-base"
        }
    }

@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}

# ---------------------------------------------------------------------------
# Business Analysis Endpoints
# ---------------------------------------------------------------------------

@app.post("/api/analyze")
async def analyze_business(query: BusinessQuery):
    """
    Analyze a business and generate intelligence report.
    
    Orchestrator routes to:
    1. Researcher: gathers live data (via SerpAPI or placeholder)
    2. Analyst: analyzes sentiment and creates report
    3. Knowledge Manager: saves data to knowledge base
    """
    try:
        if not query.business_name:
            raise HTTPException(status_code=400, detail="business_name is required")
        
        result = orchestrator.analyze_business(
            business_name=query.business_name,
            location=query.location,
            category=query.category,
            aspect=query.aspect
        )
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/search-top-businesses")
async def search_top_businesses(category: str, city: str):
    """
    Find top-rated businesses of a category in a city.
    """
    try:
        if not category or not city:
            raise HTTPException(status_code=400, detail="category and city are required")
        
        result = orchestrator.search_top_businesses(category, city)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ---------------------------------------------------------------------------
# Knowledge Base Endpoints
# ---------------------------------------------------------------------------

@app.post("/api/knowledge-base")
async def manage_knowledge_base(query: KnowledgeBaseQuery):
    """
    Manage knowledge base: build index, search, or add content.
    
    Operations:
    - "build": Index all files in corpus_path (data/)
    - "search": Query the knowledge base
    - "add": Add new text content to knowledge base
    """
    try:
        operation = query.operation.lower()
        
        if operation == "build":
            result = orchestrator.build_knowledge_base(query.corpus_path)
        elif operation == "search":
            if not query.query:
                raise HTTPException(status_code=400, detail="query is required for search")
            result = orchestrator.search_knowledge_base(query.query)
        elif operation == "add":
            if not query.text:
                raise HTTPException(status_code=400, detail="text is required to add")
            result = orchestrator.add_to_knowledge_base(query.text, query.source)
        else:
            raise HTTPException(status_code=400, detail=f"Unknown operation: {operation}")
        
        return {"success": True, "data": result}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/knowledge-base/status")
async def knowledge_base_status():
    """Get current status and document count of knowledge base."""
    try:
        status = orchestrator.get_knowledge_base_status()
        return {"success": True, "data": status}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ---------------------------------------------------------------------------
# File Upload for Knowledge Base
# ---------------------------------------------------------------------------

@app.post("/api/upload-documents")
async def upload_documents(files: list[UploadFile] = File(...)):
    """
    Upload multiple files to knowledge base.
    Supports .txt, .md, .csv files.
    """
    try:
        uploaded_count = 0
        chunks_added = 0
        
        for file in files:
            if file.filename.endswith(('.txt', '.md', '.csv')):
                content = await file.read()
                text = content.decode('utf-8', errors='ignore')
                result = orchestrator.add_to_knowledge_base(
                    text,
                    source=f"upload_{file.filename}"
                )
                uploaded_count += 1
                chunks_added += result.get("chunks_added", 0)
        
        return {
            "success": True,
            "files_uploaded": uploaded_count,
            "chunks_added": chunks_added
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ---------------------------------------------------------------------------
# Error Handlers
# ---------------------------------------------------------------------------

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler for unhandled errors."""
    return JSONResponse(
        status_code=500,
        content={"success": False, "error": str(exc)}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
