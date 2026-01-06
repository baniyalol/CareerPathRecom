"""
Data loading utilities for CareerGraph.
Handles loading and parsing of CSV data files.
"""

import pandas as pd
from pathlib import Path
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)

# Get the data directory path
DATA_DIR = Path(__file__).parent.parent / "data"


def load_jobs() -> pd.DataFrame:
    """
    Load jobs data from CSV file.
    
    Returns:
        DataFrame with columns: job_id, title, level, department, description, avg_salary
    """
    jobs_path = DATA_DIR / "jobs.csv"
    logger.info(f"Loading jobs from {jobs_path}")
    
    df = pd.read_csv(jobs_path)
    df['level'] = df['level'].astype(int)
    df['avg_salary'] = df['avg_salary'].astype(int)
    
    logger.info(f"Loaded {len(df)} jobs")
    return df


def load_skills() -> pd.DataFrame:
    """
    Load skills data from CSV file.
    
    Returns:
        DataFrame with columns: skill_id, name, category, difficulty, learning_hours, resources
    """
    skills_path = DATA_DIR / "skills.csv"
    logger.info(f"Loading skills from {skills_path}")
    
    df = pd.read_csv(skills_path)
    df['difficulty'] = df['difficulty'].astype(int)
    df['learning_hours'] = df['learning_hours'].astype(int)
    
    logger.info(f"Loaded {len(df)} skills")
    return df


def load_transitions() -> pd.DataFrame:
    """
    Load career transitions data from CSV file.
    
    Returns:
        DataFrame with columns: from_job_id, to_job_id, probability, years_typical, required_skills
    """
    transitions_path = DATA_DIR / "transitions.csv"
    logger.info(f"Loading transitions from {transitions_path}")
    
    df = pd.read_csv(transitions_path)
    df['probability'] = df['probability'].astype(float)
    df['years_typical'] = df['years_typical'].astype(int)
    
    # Parse required_skills from comma-separated string to list
    df['required_skills_list'] = df['required_skills'].apply(
        lambda x: [s.strip() for s in x.split(',')] if pd.notna(x) else []
    )
    
    logger.info(f"Loaded {len(df)} transitions")
    return df


def get_job_by_id(jobs_df: pd.DataFrame, job_id: str) -> Dict[str, Any]:
    """
    Get job details by job ID.
    
    Args:
        jobs_df: DataFrame of jobs
        job_id: The job ID to look up
        
    Returns:
        Dictionary with job details
    """
    job = jobs_df[jobs_df['job_id'] == job_id]
    if job.empty:
        return None
    return job.iloc[0].to_dict()


def get_job_by_title(jobs_df: pd.DataFrame, title: str) -> Dict[str, Any]:
    """
    Get job details by title (case-insensitive).
    
    Args:
        jobs_df: DataFrame of jobs
        title: The job title to look up
        
    Returns:
        Dictionary with job details
    """
    job = jobs_df[jobs_df['title'].str.lower() == title.lower()]
    if job.empty:
        return None
    return job.iloc[0].to_dict()


def get_skill_by_name(skills_df: pd.DataFrame, name: str) -> Dict[str, Any]:
    """
    Get skill details by name (case-insensitive).
    
    Args:
        skills_df: DataFrame of skills
        name: The skill name to look up
        
    Returns:
        Dictionary with skill details
    """
    skill = skills_df[skills_df['name'].str.lower() == name.lower()]
    if skill.empty:
        return None
    return skill.iloc[0].to_dict()


def parse_resources(resources_str: str) -> List[Dict[str, str]]:
    """
    Parse resources string into list of resource dictionaries.
    
    Args:
        resources_str: Comma-separated string of "name|url" pairs
        
    Returns:
        List of dictionaries with 'name' and 'url' keys
    """
    if pd.isna(resources_str) or not resources_str:
        return []
    
    resources = []
    for resource in resources_str.split(','):
        parts = resource.strip().split('|')
        if len(parts) == 2:
            resources.append({
                'name': parts[0].strip(),
                'url': parts[1].strip()
            })
    
    return resources


def get_all_job_titles(jobs_df: pd.DataFrame) -> List[str]:
    """
    Get list of all job titles.
    
    Args:
        jobs_df: DataFrame of jobs
        
    Returns:
        List of job titles
    """
    return jobs_df['title'].tolist()


def get_all_skill_names(skills_df: pd.DataFrame) -> List[str]:
    """
    Get list of all skill names.
    
    Args:
        skills_df: DataFrame of skills
        
    Returns:
        List of skill names
    """
    return skills_df['name'].tolist()


