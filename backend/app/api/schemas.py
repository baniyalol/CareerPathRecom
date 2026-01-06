"""
Pydantic Schemas for CareerGraph API.
Defines request/response models for all endpoints.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from enum import Enum


# ==================== Enums ====================

class Department(str, Enum):
    ENGINEERING = "Engineering"
    DATA = "Data"
    PRODUCT = "Product"
    DESIGN = "Design"


# ==================== Base Models ====================

class Resource(BaseModel):
    """Learning resource model."""
    name: str = Field(..., description="Resource name")
    url: str = Field(..., description="Resource URL")


class SkillBase(BaseModel):
    """Base skill model."""
    name: str = Field(..., description="Skill name")
    category: str = Field(..., description="Skill category")
    difficulty: int = Field(..., ge=1, le=5, description="Difficulty level 1-5")
    learning_hours: int = Field(..., description="Estimated hours to learn")


class SkillDetail(SkillBase):
    """Detailed skill model with resources."""
    skill_id: str = Field(default="", description="Skill ID")
    resources: List[Resource] = Field(default=[], description="Learning resources")


class JobBase(BaseModel):
    """Base job model."""
    job_id: str = Field(..., description="Job ID")
    title: str = Field(..., description="Job title")
    level: int = Field(..., ge=1, le=10, description="Career level")
    department: str = Field(..., description="Department name")


class JobDetail(JobBase):
    """Detailed job model."""
    description: str = Field(default="", description="Job description")
    avg_salary: int = Field(default=0, description="Average salary")
    skills: List[str] = Field(default=[], description="Required skills")


class TransitionInfo(BaseModel):
    """Career transition information."""
    from_job: str = Field(..., description="Source job ID")
    probability: float = Field(..., ge=0, le=1, description="Transition probability")
    years_typical: int = Field(..., description="Typical years for transition")
    required_skills: List[str] = Field(default=[], description="Required skills")


class PathStep(BaseModel):
    """A step in the career path."""
    step: int = Field(..., description="Step number")
    job_id: str = Field(..., description="Job ID")
    title: str = Field(..., description="Job title")
    level: int = Field(..., description="Career level")
    department: str = Field(..., description="Department")
    description: str = Field(default="", description="Job description")
    avg_salary: int = Field(default=0, description="Average salary")
    skills: List[str] = Field(default=[], description="Job skills")
    transition: Optional[TransitionInfo] = Field(None, description="Transition details")


class SalaryProgression(BaseModel):
    """Salary progression information."""
    start: int = Field(..., description="Starting salary")
    end: int = Field(..., description="Ending salary")
    growth: int = Field(..., description="Absolute salary growth")
    growth_percent: float = Field(..., description="Percentage salary growth")


# ==================== Request Models ====================

class RecommendPathRequest(BaseModel):
    """Request body for career path recommendation."""
    current_role: str = Field(
        ..., 
        description="Current job title",
        examples=["Junior Developer"]
    )
    target_role: str = Field(
        ..., 
        description="Target job title",
        examples=["Engineering Manager"]
    )
    current_skills: List[str] = Field(
        default=[],
        description="List of skills user currently has",
        examples=[["Python", "JavaScript", "Git"]]
    )
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "current_role": "Junior Developer",
                    "target_role": "Engineering Manager",
                    "current_skills": ["Python", "JavaScript", "Git", "SQL"]
                }
            ]
        }
    }


class SkillGapRequest(BaseModel):
    """Request body for skill gap analysis."""
    current_role: str = Field(
        ...,
        description="Current job title"
    )
    target_role: str = Field(
        ...,
        description="Target job title"
    )
    current_skills: List[str] = Field(
        default=[],
        description="List of skills user currently has"
    )
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "current_role": "Software Developer",
                    "target_role": "Tech Lead",
                    "current_skills": ["Python", "JavaScript", "React", "SQL"]
                }
            ]
        }
    }


class SkillResourceRequest(BaseModel):
    """Request for skill resources."""
    skills: List[str] = Field(
        ...,
        description="List of skill names",
        min_length=1
    )


# ==================== Response Models ====================

class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
    graph_loaded: bool = Field(..., description="Whether graph is loaded")


class GraphStats(BaseModel):
    """Graph statistics."""
    total_jobs: int = Field(..., description="Total number of jobs")
    total_transitions: int = Field(..., description="Total number of transitions")
    departments: List[str] = Field(..., description="List of departments")


class GraphNode(BaseModel):
    """Graph node for visualization."""
    id: str = Field(..., description="Node ID (job ID)")
    title: str = Field(..., description="Job title")
    level: int = Field(..., description="Career level")
    department: str = Field(..., description="Department")
    description: str = Field(default="", description="Job description")
    avg_salary: int = Field(default=0, description="Average salary")
    skills: List[str] = Field(default=[], description="Required skills")


class GraphLink(BaseModel):
    """Graph link for visualization."""
    source: str = Field(..., description="Source node ID")
    target: str = Field(..., description="Target node ID")
    probability: float = Field(..., description="Transition probability")
    years_typical: int = Field(..., description="Typical years")
    required_skills: List[str] = Field(default=[], description="Required skills")
    weight: float = Field(..., description="Edge weight")


class GraphResponse(BaseModel):
    """Full graph data response."""
    nodes: List[GraphNode] = Field(..., description="Graph nodes")
    links: List[GraphLink] = Field(..., description="Graph edges")
    stats: GraphStats = Field(..., description="Graph statistics")


class PathResponse(BaseModel):
    """Career path recommendation response."""
    path: List[str] = Field(..., description="List of job IDs in path")
    path_length: int = Field(..., description="Number of jobs in path")
    num_transitions: int = Field(..., description="Number of transitions")
    total_weight: float = Field(..., description="Total path weight")
    estimated_years: int = Field(..., description="Estimated years to complete")
    all_required_skills: List[str] = Field(..., description="All skills needed")
    salary_progression: SalaryProgression = Field(..., description="Salary info")
    steps: List[PathStep] = Field(..., description="Detailed path steps")


class PathWithGapsResponse(BaseModel):
    """Career path with skill gap analysis."""
    path_summary: Dict[str, Any] = Field(..., description="Path summary")
    skill_summary: Dict[str, Any] = Field(..., description="Skill summary")
    steps: List[Dict[str, Any]] = Field(..., description="Steps with gap analysis")
    all_missing_skills: List[SkillDetail] = Field(..., description="All missing skills")


class SkillGapResponse(BaseModel):
    """Skill gap analysis response."""
    target_job: JobDetail = Field(..., description="Target job details")
    analysis: Dict[str, Any] = Field(..., description="Gap analysis stats")
    matching_skills: List[str] = Field(..., description="Skills user has")
    missing_skills: List[SkillDetail] = Field(..., description="Skills user needs")
    learning_estimate: Dict[str, Any] = Field(..., description="Learning time estimate")


class JobListResponse(BaseModel):
    """List of jobs response."""
    jobs: List[JobDetail] = Field(..., description="List of jobs")
    total: int = Field(..., description="Total count")


class SkillListResponse(BaseModel):
    """List of skills response."""
    skills: List[str] = Field(..., description="List of skill names")
    total: int = Field(..., description="Total count")


class LearningPathResponse(BaseModel):
    """Learning path response."""
    total_skills: int = Field(..., description="Total skills to learn")
    total_hours: int = Field(..., description="Total learning hours")
    total_weeks_part_time: float = Field(..., description="Weeks at 10hr/week")
    total_weeks_full_time: float = Field(..., description="Weeks at 40hr/week")
    phases: List[Dict[str, Any]] = Field(..., description="Learning phases")


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str = Field(..., description="Error message")
    details: Optional[str] = Field(None, description="Error details")
    suggestions: Optional[List[str]] = Field(None, description="Suggestions")


