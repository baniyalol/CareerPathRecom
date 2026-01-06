"""
API Routes for CareerGraph.
Defines all REST endpoints for the career recommendation system.
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
import logging

from .schemas import (
    HealthResponse,
    GraphResponse,
    PathResponse,
    PathWithGapsResponse,
    RecommendPathRequest,
    SkillGapRequest,
    SkillGapResponse,
    JobListResponse,
    SkillListResponse,
    LearningPathResponse,
    SkillResourceRequest,
    ErrorResponse,
)
from ..core import (
    get_career_graph,
    PathFinder,
    SkillGapAnalyzer,
    get_resource_mapper,
)

logger = logging.getLogger(__name__)

router = APIRouter()


# ==================== Health & Info ====================

@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health Check",
    description="Check API health status and graph loading state."
)
async def health_check():
    """
    Health check endpoint.
    
    Returns service status and whether the career graph is loaded.
    """
    try:
        graph = get_career_graph()
        graph_loaded = graph.graph.number_of_nodes() > 0
    except Exception:
        graph_loaded = False
    
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        graph_loaded=graph_loaded
    )


# ==================== Graph Data ====================

@router.get(
    "/graph",
    response_model=GraphResponse,
    summary="Get Full Graph",
    description="Get complete graph data for visualization."
)
async def get_graph():
    """
    Get full career graph data.
    
    Returns all nodes (jobs) and edges (transitions) for
    rendering an interactive graph visualization.
    """
    try:
        graph = get_career_graph()
        graph_data = graph.get_graph_data()
        return graph_data
    except Exception as e:
        logger.error(f"Error getting graph: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Career Path ====================

@router.post(
    "/recommend-path",
    response_model=PathWithGapsResponse,
    responses={404: {"model": ErrorResponse}},
    summary="Recommend Career Path",
    description="Find optimal career path with skill gap analysis."
)
async def recommend_path(request: RecommendPathRequest):
    """
    Recommend optimal career path between two roles.
    
    Uses Dijkstra's algorithm to find the path with:
    - Minimum transitions
    - Highest transition probabilities
    - Complete skill gap analysis for each step
    """
    try:
        analyzer = SkillGapAnalyzer()
        result = analyzer.analyze_path_gaps(
            current_role=request.current_role,
            target_role=request.target_role,
            current_skills=request.current_skills
        )
        
        if 'error' in result:
            raise HTTPException(
                status_code=404,
                detail={
                    "error": result['error'],
                    "suggestions": result.get('suggestions', [])
                }
            )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error recommending path: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/path/{source_id}/{target_id}",
    response_model=PathResponse,
    responses={404: {"model": ErrorResponse}},
    summary="Find Path by Job IDs",
    description="Find shortest path between two job IDs."
)
async def find_path_by_id(source_id: str, target_id: str):
    """
    Find optimal path between two jobs using their IDs.
    """
    try:
        finder = PathFinder()
        result = finder.find_shortest_path(source_id, target_id)
        
        if not result:
            raise HTTPException(
                status_code=404,
                detail=f"No path found from {source_id} to {target_id}"
            )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error finding path: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/paths/{source_id}/{target_id}",
    summary="Find Multiple Paths",
    description="Find multiple career paths between two jobs."
)
async def find_multiple_paths(
    source_id: str,
    target_id: str,
    k: int = Query(default=3, ge=1, le=10, description="Number of paths")
):
    """
    Find k shortest paths between two jobs.
    """
    try:
        finder = PathFinder()
        results = finder.find_k_shortest_paths(source_id, target_id, k=k)
        
        if not results:
            raise HTTPException(
                status_code=404,
                detail=f"No paths found from {source_id} to {target_id}"
            )
        
        return {"paths": results, "count": len(results)}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error finding paths: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Skill Gaps ====================

@router.post(
    "/skill-gaps",
    response_model=SkillGapResponse,
    responses={404: {"model": ErrorResponse}},
    summary="Analyze Skill Gaps",
    description="Analyze skill gaps for a target role."
)
async def analyze_skill_gaps(request: SkillGapRequest):
    """
    Analyze skill gaps between current skills and target role requirements.
    
    Returns:
    - Skills you already have
    - Skills you're missing
    - Learning resources for missing skills
    - Estimated learning time
    """
    try:
        graph = get_career_graph()
        analyzer = SkillGapAnalyzer()
        
        # Get target job by title
        target = graph.get_node_by_title(request.target_role)
        if not target:
            raise HTTPException(
                status_code=404,
                detail=f"Job not found: {request.target_role}"
            )
        
        result = analyzer.analyze_gap(
            current_skills=request.current_skills,
            target_job_id=target[0]
        )
        
        if 'error' in result:
            raise HTTPException(status_code=404, detail=result['error'])
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing skill gaps: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/learning-path",
    response_model=LearningPathResponse,
    summary="Generate Learning Path",
    description="Generate optimized learning path for skills."
)
async def generate_learning_path(request: SkillResourceRequest):
    """
    Generate an optimized learning path for a set of skills.
    
    Orders skills by:
    - Category (fundamentals first)
    - Difficulty (easier skills first)
    """
    try:
        mapper = get_resource_mapper()
        result = mapper.get_learning_path(request.skills)
        return result
        
    except Exception as e:
        logger.error(f"Error generating learning path: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Jobs ====================

@router.get(
    "/jobs",
    response_model=JobListResponse,
    summary="List All Jobs",
    description="Get list of all available job positions."
)
async def list_jobs(
    department: Optional[str] = Query(None, description="Filter by department")
):
    """
    List all jobs, optionally filtered by department.
    """
    try:
        graph = get_career_graph()
        
        if department:
            jobs = graph.get_jobs_by_department(department)
        else:
            jobs = graph.get_all_jobs()
        
        return JobListResponse(jobs=jobs, total=len(jobs))
        
    except Exception as e:
        logger.error(f"Error listing jobs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/jobs/{job_id}",
    summary="Get Job Details",
    description="Get detailed information about a specific job."
)
async def get_job(job_id: str):
    """
    Get details for a specific job by ID.
    """
    try:
        graph = get_career_graph()
        job = graph.get_node(job_id)
        
        if not job:
            raise HTTPException(
                status_code=404,
                detail=f"Job not found: {job_id}"
            )
        
        job['job_id'] = job_id
        return job
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting job: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/jobs/{job_id}/next",
    summary="Get Next Career Steps",
    description="Get possible next positions from a job."
)
async def get_next_positions(job_id: str):
    """
    Get all possible next career positions from the current job.
    """
    try:
        graph = get_career_graph()
        
        if not graph.get_node(job_id):
            raise HTTPException(
                status_code=404,
                detail=f"Job not found: {job_id}"
            )
        
        successors = graph.get_successors(job_id)
        return {
            "current_job": job_id,
            "next_positions": successors,
            "count": len(successors)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting next positions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/jobs/{job_id}/previous",
    summary="Get Previous Career Steps",
    description="Get positions that can lead to this job."
)
async def get_previous_positions(job_id: str):
    """
    Get all positions that can transition to this job.
    """
    try:
        graph = get_career_graph()
        
        if not graph.get_node(job_id):
            raise HTTPException(
                status_code=404,
                detail=f"Job not found: {job_id}"
            )
        
        predecessors = graph.get_predecessors(job_id)
        return {
            "target_job": job_id,
            "previous_positions": predecessors,
            "count": len(predecessors)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting previous positions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Skills ====================

@router.get(
    "/skills",
    response_model=SkillListResponse,
    summary="List All Skills",
    description="Get list of all available skills."
)
async def list_skills():
    """
    List all skills in the system.
    """
    try:
        mapper = get_resource_mapper()
        skills = mapper.skills_df['name'].tolist()
        return SkillListResponse(skills=sorted(skills), total=len(skills))
        
    except Exception as e:
        logger.error(f"Error listing skills: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/skills/{skill_name}",
    summary="Get Skill Details",
    description="Get detailed information about a skill."
)
async def get_skill(skill_name: str):
    """
    Get details for a specific skill including learning resources.
    """
    try:
        mapper = get_resource_mapper()
        skill = mapper.get_resources_for_skill(skill_name)
        
        if not skill:
            raise HTTPException(
                status_code=404,
                detail=f"Skill not found: {skill_name}"
            )
        
        return skill
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting skill: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/skills/category/{category}",
    summary="Get Skills by Category",
    description="Get all skills in a category."
)
async def get_skills_by_category(category: str):
    """
    Get all skills and resources in a specific category.
    """
    try:
        mapper = get_resource_mapper()
        skills = mapper.get_resources_by_category(category)
        
        return {
            "category": category,
            "skills": skills,
            "count": len(skills)
        }
        
    except Exception as e:
        logger.error(f"Error getting skills by category: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/categories",
    summary="List Skill Categories",
    description="Get all skill categories with counts."
)
async def list_categories():
    """
    List all skill categories.
    """
    try:
        mapper = get_resource_mapper()
        categories = mapper.get_all_categories()
        return {"categories": categories, "count": len(categories)}
        
    except Exception as e:
        logger.error(f"Error listing categories: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Search ====================

@router.get(
    "/search/skills",
    summary="Search Skills",
    description="Search for skills by keyword."
)
async def search_skills(
    q: str = Query(..., min_length=2, description="Search query")
):
    """
    Search for skills by keyword.
    """
    try:
        mapper = get_resource_mapper()
        results = mapper.search_resources(q)
        return {"query": q, "results": results, "count": len(results)}
        
    except Exception as e:
        logger.error(f"Error searching skills: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/search/jobs",
    summary="Search Jobs",
    description="Search for jobs by title or department."
)
async def search_jobs(
    q: str = Query(..., min_length=2, description="Search query")
):
    """
    Search for jobs by title or department.
    """
    try:
        graph = get_career_graph()
        all_jobs = graph.get_all_jobs()
        
        q_lower = q.lower()
        results = [
            job for job in all_jobs
            if q_lower in job['title'].lower() or
               q_lower in job['department'].lower() or
               q_lower in job.get('description', '').lower()
        ]
        
        return {"query": q, "results": results, "count": len(results)}
        
    except Exception as e:
        logger.error(f"Error searching jobs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


