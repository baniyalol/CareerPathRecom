"""
Path Finder Module for CareerGraph.
Implements Dijkstra's algorithm for finding optimal career paths.
"""

import networkx as nx
from typing import Dict, List, Any, Optional, Tuple
import logging

from .graph_builder import CareerGraph, get_career_graph

logger = logging.getLogger(__name__)


class PathFinder:
    """
    Finds optimal career paths using graph algorithms.
    
    Uses Dijkstra's algorithm where edge weights represent
    difficulty of transition (lower = easier).
    """
    
    def __init__(self, graph: Optional[CareerGraph] = None):
        """
        Initialize PathFinder.
        
        Args:
            graph: CareerGraph instance (uses global instance if not provided)
        """
        self.career_graph = graph or get_career_graph()
        self.graph = self.career_graph.graph
    
    def find_shortest_path(
        self, 
        source: str, 
        target: str
    ) -> Optional[Dict[str, Any]]:
        """
        Find the optimal (shortest weighted) path between two jobs.
        
        Args:
            source: Source job ID
            target: Target job ID
            
        Returns:
            Dictionary with path details or None if no path exists
        """
        try:
            # Use Dijkstra's algorithm
            path = nx.dijkstra_path(self.graph, source, target, weight='weight')
            path_length = nx.dijkstra_path_length(self.graph, source, target, weight='weight')
            
            return self._build_path_response(path, path_length)
            
        except nx.NetworkXNoPath:
            logger.warning(f"No path found from {source} to {target}")
            return None
        except nx.NodeNotFound as e:
            logger.error(f"Node not found: {e}")
            return None
    
    def find_shortest_path_by_title(
        self,
        source_title: str,
        target_title: str
    ) -> Optional[Dict[str, Any]]:
        """
        Find optimal path between jobs using titles.
        
        Args:
            source_title: Source job title (case-insensitive)
            target_title: Target job title (case-insensitive)
            
        Returns:
            Dictionary with path details or None if no path exists
        """
        source_node = self.career_graph.get_node_by_title(source_title)
        target_node = self.career_graph.get_node_by_title(target_title)
        
        if not source_node:
            logger.error(f"Source job not found: {source_title}")
            return None
        if not target_node:
            logger.error(f"Target job not found: {target_title}")
            return None
        
        return self.find_shortest_path(source_node[0], target_node[0])
    
    def find_all_paths(
        self,
        source: str,
        target: str,
        max_paths: int = 5,
        cutoff: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Find all simple paths between two jobs.
        
        Args:
            source: Source job ID
            target: Target job ID
            max_paths: Maximum number of paths to return
            cutoff: Maximum path length (number of edges)
            
        Returns:
            List of path dictionaries, sorted by total weight
        """
        try:
            all_paths = list(nx.all_simple_paths(
                self.graph, source, target, cutoff=cutoff
            ))
            
            # Calculate weights and build responses
            path_responses = []
            for path in all_paths[:max_paths * 2]:  # Get more than needed for sorting
                weight = self._calculate_path_weight(path)
                response = self._build_path_response(path, weight)
                path_responses.append(response)
            
            # Sort by total weight (lower is better)
            path_responses.sort(key=lambda x: x['total_weight'])
            
            return path_responses[:max_paths]
            
        except nx.NetworkXError as e:
            logger.error(f"Error finding paths: {e}")
            return []
    
    def find_k_shortest_paths(
        self,
        source: str,
        target: str,
        k: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Find k shortest paths using Yen's algorithm.
        
        Args:
            source: Source job ID
            target: Target job ID
            k: Number of paths to find
            
        Returns:
            List of path dictionaries
        """
        try:
            paths_generator = nx.shortest_simple_paths(
                self.graph, source, target, weight='weight'
            )
            
            paths = []
            for i, path in enumerate(paths_generator):
                if i >= k:
                    break
                weight = self._calculate_path_weight(path)
                paths.append(self._build_path_response(path, weight))
            
            return paths
            
        except nx.NetworkXNoPath:
            logger.warning(f"No path found from {source} to {target}")
            return []
        except nx.NodeNotFound as e:
            logger.error(f"Node not found: {e}")
            return []
    
    def _calculate_path_weight(self, path: List[str]) -> float:
        """Calculate total weight of a path."""
        total_weight = 0
        for i in range(len(path) - 1):
            edge_data = self.graph.edges[path[i], path[i + 1]]
            total_weight += edge_data.get('weight', 1)
        return total_weight
    
    def _build_path_response(
        self, 
        path: List[str], 
        total_weight: float
    ) -> Dict[str, Any]:
        """
        Build detailed path response with all step information.
        
        Args:
            path: List of job IDs in the path
            total_weight: Total path weight
            
        Returns:
            Detailed path dictionary
        """
        steps = []
        total_years = 0
        all_required_skills = set()
        
        for i, job_id in enumerate(path):
            node_data = self.graph.nodes[job_id]
            
            step = {
                'step': i + 1,
                'job_id': job_id,
                'title': node_data.get('title', ''),
                'level': node_data.get('level', 0),
                'department': node_data.get('department', ''),
                'description': node_data.get('description', ''),
                'avg_salary': node_data.get('avg_salary', 0),
                'skills': node_data.get('skills', [])
            }
            
            # Add transition info if not the first step
            if i > 0:
                edge_data = self.graph.edges[path[i - 1], job_id]
                step['transition'] = {
                    'from_job': path[i - 1],
                    'probability': edge_data.get('probability', 0),
                    'years_typical': edge_data.get('years_typical', 0),
                    'required_skills': edge_data.get('required_skills', [])
                }
                total_years += edge_data.get('years_typical', 0)
                all_required_skills.update(edge_data.get('required_skills', []))
            
            steps.append(step)
        
        # Calculate salary progression
        start_salary = steps[0]['avg_salary'] if steps else 0
        end_salary = steps[-1]['avg_salary'] if steps else 0
        salary_growth = end_salary - start_salary
        salary_growth_percent = (salary_growth / start_salary * 100) if start_salary > 0 else 0
        
        return {
            'path': path,
            'path_length': len(path),
            'num_transitions': len(path) - 1,
            'total_weight': round(total_weight, 2),
            'estimated_years': total_years,
            'all_required_skills': sorted(list(all_required_skills)),
            'salary_progression': {
                'start': start_salary,
                'end': end_salary,
                'growth': salary_growth,
                'growth_percent': round(salary_growth_percent, 1)
            },
            'steps': steps
        }
    
    def get_reachable_from(
        self, 
        source: str, 
        max_steps: int = 3
    ) -> Dict[str, Any]:
        """
        Get all jobs reachable from a source within n steps.
        
        Args:
            source: Source job ID
            max_steps: Maximum number of transitions
            
        Returns:
            Dictionary with reachable jobs by step count
        """
        if source not in self.graph:
            return {'error': f'Job not found: {source}'}
        
        reachable = {}
        
        for step in range(1, max_steps + 1):
            # Use BFS up to step distance
            distances = nx.single_source_shortest_path_length(
                self.graph, source, cutoff=step
            )
            
            jobs_at_step = []
            for job_id, dist in distances.items():
                if dist == step:
                    node_data = self.graph.nodes[job_id]
                    jobs_at_step.append({
                        'job_id': job_id,
                        'title': node_data.get('title', ''),
                        'level': node_data.get('level', 0),
                        'department': node_data.get('department', '')
                    })
            
            reachable[f'step_{step}'] = sorted(
                jobs_at_step, 
                key=lambda x: x['level']
            )
        
        return {
            'source': source,
            'source_title': self.graph.nodes[source].get('title', ''),
            'reachable': reachable,
            'total_reachable': sum(len(v) for v in reachable.values())
        }
    
    def get_paths_to(
        self,
        target: str,
        max_steps: int = 3
    ) -> Dict[str, Any]:
        """
        Get all jobs that can reach the target within n steps.
        
        Args:
            target: Target job ID
            max_steps: Maximum number of transitions
            
        Returns:
            Dictionary with source jobs by step count
        """
        if target not in self.graph:
            return {'error': f'Job not found: {target}'}
        
        # Use reverse graph for finding predecessors
        reverse_graph = self.graph.reverse()
        
        sources = {}
        
        for step in range(1, max_steps + 1):
            distances = nx.single_source_shortest_path_length(
                reverse_graph, target, cutoff=step
            )
            
            jobs_at_step = []
            for job_id, dist in distances.items():
                if dist == step:
                    node_data = self.graph.nodes[job_id]
                    jobs_at_step.append({
                        'job_id': job_id,
                        'title': node_data.get('title', ''),
                        'level': node_data.get('level', 0),
                        'department': node_data.get('department', '')
                    })
            
            sources[f'step_{step}'] = sorted(
                jobs_at_step,
                key=lambda x: x['level']
            )
        
        return {
            'target': target,
            'target_title': self.graph.nodes[target].get('title', ''),
            'sources': sources,
            'total_sources': sum(len(v) for v in sources.values())
        }


