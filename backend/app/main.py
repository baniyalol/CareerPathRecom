"""
CareerGraph API - Main Entry Point

A Graph-Based Career Path Recommendation System.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .api.routes import router
from .core import get_career_graph

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    Initializes resources on startup and cleans up on shutdown.
    """
    # Startup: Load and cache the career graph
    logger.info("🚀 Starting CareerGraph API...")
    try:
        graph = get_career_graph()
        logger.info(f"✅ Career graph loaded: {graph.graph.number_of_nodes()} jobs, "
                   f"{graph.graph.number_of_edges()} transitions")
    except Exception as e:
        logger.error(f"❌ Failed to load career graph: {e}")
    
    yield
    
    # Shutdown
    logger.info("👋 Shutting down CareerGraph API...")


# Create FastAPI application
app = FastAPI(
    title="CareerGraph API",
    description="""
## 🚀 CareerGraph - Graph-Based Career Path Recommendation System

CareerGraph helps professionals navigate their career progression by:

- **Visualizing Career Paths**: Interactive graph showing all possible career transitions
- **Finding Optimal Paths**: Uses Dijkstra's algorithm to find the best route to your dream job
- **Analyzing Skill Gaps**: Identifies missing skills for each career transition
- **Recommending Resources**: Curated learning resources for skill development

### Key Features

- 📊 **Graph Visualization**: Full career graph data for interactive exploration
- 🎯 **Path Finding**: Optimal career path recommendations
- 📚 **Skill Analysis**: Detailed skill gap analysis with learning estimates
- 🔍 **Search**: Find jobs and skills easily

### Getting Started

1. Use `/graph` to get full graph data for visualization
2. Use `/recommend-path` to find your optimal career path
3. Use `/skill-gaps` to analyze what skills you need to develop
4. Use `/jobs` and `/skills` to explore available options
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
    contact={
        "name": "CareerGraph Team",
        "url": "https://github.com/yourusername/careergraph",
    },
    license_info={
        "name": "MIT",
        "url": "https://opensource.org/licenses/MIT",
    },
)

# Configure CORS for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(router, tags=["Career Graph API"])


# Root endpoint
@app.get("/", include_in_schema=False)
async def root():
    """Root endpoint with API information."""
    return JSONResponse({
        "name": "CareerGraph API",
        "version": "1.0.0",
        "description": "Graph-Based Career Path Recommendation System",
        "docs": "/docs",
        "health": "/health",
        "endpoints": {
            "graph": "/graph",
            "recommend_path": "/recommend-path",
            "skill_gaps": "/skill-gaps",
            "jobs": "/jobs",
            "skills": "/skills"
        }
    })


# Exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler for unhandled errors."""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc) if app.debug else "An unexpected error occurred"
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )


