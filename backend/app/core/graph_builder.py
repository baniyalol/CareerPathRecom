"""
Graph Builder Module for CareerGraph.
Constructs the career progression graph using NetworkX.
"""

import networkx as nx
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
import logging

from ..utils.loaders import load_jobs, load_skills, load_transitions

logger = logging.getLogger(__name__)


class CareerGraph:
    """
    Builds and manages the career progression graph.
    
    The graph is a directed weighted graph where:
    - Nodes represent job positions
    - Edges represent possible career transitions
    - Edge weights are inverse of transition probability (lower = easier)
    """
    
    def __init__(self):
        """Initialize the career graph."""
        self.graph: nx.DiGraph = nx.DiGraph()
        self.jobs_df: Optional[pd.DataFrame] = None
        self.skills_df: Optional[pd.DataFrame] = None
        self.transitions_df: Optional[pd.DataFrame] = None
        self._job_skills_map: Dict[str, List[str]] = {}
        
    def build(self) -> None:
        """
        Build the career graph from data files.
        Loads jobs, skills, and transitions, then constructs the graph.
        """
        logger.info("Building career graph...")
        
        # Load data
        self.jobs_df = load_jobs()
        self.skills_df = load_skills()
        self.transitions_df = load_transitions()
        
        # Build job-skills mapping from transitions
        self._build_job_skills_map()
        
        # Add nodes (jobs)
        self._add_job_nodes()
        
        # Add edges (transitions)
        self._add_transition_edges()
        
        logger.info(f"Career graph built with {self.graph.number_of_nodes()} nodes "
                   f"and {self.graph.number_of_edges()} edges")
    
    def _build_job_skills_map(self) -> None:
        """Build mapping of jobs to their associated skills."""
        # Extract skills from transitions and aggregate by job
        for _, row in self.transitions_df.iterrows():
            to_job = row['to_job_id']
            skills = row['required_skills_list']
            
            if to_job not in self._job_skills_map:
                self._job_skills_map[to_job] = set()
            
            self._job_skills_map[to_job].update(skills)
        
        # Convert sets to lists
        self._job_skills_map = {k: list(v) for k, v in self._job_skills_map.items()}
    
    def _add_job_nodes(self) -> None:
        """Add job nodes to the graph with their attributes."""
        for _, job in self.jobs_df.iterrows():
            job_id = job['job_id']
            
            # Get skills for this job
            skills = self._job_skills_map.get(job_id, [])
            
            self.graph.add_node(
                job_id,
                title=job['title'],
                level=job['level'],
                department=job['department'],
                description=job['description'],
                avg_salary=job['avg_salary'],
                skills=skills
            )
    
    def _add_transition_edges(self) -> None:
        """Add transition edges to the graph with weights."""
        for _, trans in self.transitions_df.iterrows():
            from_job = trans['from_job_id']
            to_job = trans['to_job_id']
            probability = trans['probability']
            years = trans['years_typical']
            required_skills = trans['required_skills_list']
            
            # Edge weight is inverse of probability (lower = easier transition)
            # Also factor in time - shorter transitions are preferred
            weight = (1 / probability) * (1 + years * 0.1)
            
            self.graph.add_edge(
                from_job,
                to_job,
                probability=probability,
                years_typical=years,
                required_skills=required_skills,
                weight=weight
            )
    
    def get_node(self, job_id: str) -> Optional[Dict[str, Any]]:
        """
        Get node data for a job.
        
        Args:
            job_id: The job ID
            
        Returns:
            Node attributes dictionary or None
        """
        if job_id not in self.graph:
            return None
        return dict(self.graph.nodes[job_id])
    
    def get_node_by_title(self, title: str) -> Optional[Tuple[str, Dict[str, Any]]]:
        """
        Get node data by job title.
        
        Args:
            title: The job title (case-insensitive)
            
        Returns:
            Tuple of (job_id, node_attributes) or None
        """
        for node_id, data in self.graph.nodes(data=True):
            if data.get('title', '').lower() == title.lower():
                return (node_id, data)
        return None
    
    def get_edge(self, from_job: str, to_job: str) -> Optional[Dict[str, Any]]:
        """
        Get edge data between two jobs.
        
        Args:
            from_job: Source job ID
            to_job: Target job ID
            
        Returns:
            Edge attributes dictionary or None
        """
        if not self.graph.has_edge(from_job, to_job):
            return None
        return dict(self.graph.edges[from_job, to_job])
    
    def get_successors(self, job_id: str) -> List[Dict[str, Any]]:
        """
        Get all possible next positions from a job.
        
        Args:
            job_id: The current job ID
            
        Returns:
            List of dictionaries with job info and transition details
        """
        if job_id not in self.graph:
            return []
        
        successors = []
        for successor in self.graph.successors(job_id):
            edge_data = self.graph.edges[job_id, successor]
            node_data = self.graph.nodes[successor]
            
            successors.append({
                'job_id': successor,
                'title': node_data.get('title'),
                'level': node_data.get('level'),
                'department': node_data.get('department'),
                'probability': edge_data.get('probability'),
                'years_typical': edge_data.get('years_typical'),
                'required_skills': edge_data.get('required_skills', [])
            })
        
        return sorted(successors, key=lambda x: x['probability'], reverse=True)
    
    def get_predecessors(self, job_id: str) -> List[Dict[str, Any]]:
        """
        Get all possible previous positions leading to a job.
        
        Args:
            job_id: The target job ID
            
        Returns:
            List of dictionaries with job info and transition details
        """
        if job_id not in self.graph:
            return []
        
        predecessors = []
        for predecessor in self.graph.predecessors(job_id):
            edge_data = self.graph.edges[predecessor, job_id]
            node_data = self.graph.nodes[predecessor]
            
            predecessors.append({
                'job_id': predecessor,
                'title': node_data.get('title'),
                'level': node_data.get('level'),
                'department': node_data.get('department'),
                'probability': edge_data.get('probability'),
                'years_typical': edge_data.get('years_typical'),
                'required_skills': edge_data.get('required_skills', [])
            })
        
        return sorted(predecessors, key=lambda x: x['probability'], reverse=True)
    
    def get_graph_data(self) -> Dict[str, Any]:
        """
        Get full graph data for visualization.
        
        Returns:
            Dictionary with nodes and links for force-directed graph
        """
        nodes = []
        for node_id, data in self.graph.nodes(data=True):
            nodes.append({
                'id': node_id,
                'title': data.get('title', ''),
                'level': data.get('level', 0),
                'department': data.get('department', ''),
                'description': data.get('description', ''),
                'avg_salary': data.get('avg_salary', 0),
                'skills': data.get('skills', [])
            })
        
        links = []
        for source, target, data in self.graph.edges(data=True):
            links.append({
                'source': source,
                'target': target,
                'probability': data.get('probability', 0),
                'years_typical': data.get('years_typical', 0),
                'required_skills': data.get('required_skills', []),
                'weight': data.get('weight', 1)
            })
        
        return {
            'nodes': nodes,
            'links': links,
            'stats': {
                'total_jobs': len(nodes),
                'total_transitions': len(links),
                'departments': list(set(n['department'] for n in nodes))
            }
        }
    
    def get_all_jobs(self) -> List[Dict[str, Any]]:
        """
        Get list of all jobs.
        
        Returns:
            List of job dictionaries
        """
        jobs = []
        for node_id, data in self.graph.nodes(data=True):
            jobs.append({
                'job_id': node_id,
                'title': data.get('title', ''),
                'level': data.get('level', 0),
                'department': data.get('department', ''),
                'description': data.get('description', ''),
                'avg_salary': data.get('avg_salary', 0),
                'skills': data.get('skills', [])
            })
        return sorted(jobs, key=lambda x: (x['department'], x['level']))
    
    def get_jobs_by_department(self, department: str) -> List[Dict[str, Any]]:
        """
        Get jobs filtered by department.
        
        Args:
            department: Department name (case-insensitive)
            
        Returns:
            List of job dictionaries
        """
        jobs = self.get_all_jobs()
        return [j for j in jobs if j['department'].lower() == department.lower()]


# Global instance for caching
_career_graph: Optional[CareerGraph] = None


def get_career_graph() -> CareerGraph:
    """
    Get the cached career graph instance.
    Creates and builds the graph if not already initialized.
    
    Returns:
        CareerGraph instance
    """
    global _career_graph
    
    if _career_graph is None:
        _career_graph = CareerGraph()
        _career_graph.build()
    
    return _career_graph


def reset_career_graph() -> None:
    """Reset the cached career graph (useful for testing)."""
    global _career_graph
    _career_graph = None


