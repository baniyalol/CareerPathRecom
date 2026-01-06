"""
Skill Gap Analysis Module for CareerGraph.
Identifies missing skills between current and target positions.
"""

from typing import Dict, List, Any, Optional, Set
import logging
import pandas as pd

from .graph_builder import CareerGraph, get_career_graph
from .path_finder import PathFinder
from ..utils.loaders import load_skills, get_skill_by_name, parse_resources

logger = logging.getLogger(__name__)


class SkillGapAnalyzer:
    """
    Analyzes skill gaps between positions in a career path.
    
    For each transition, computes:
    - Skills the user already has
    - Skills required but missing
    - Learning resources for missing skills
    - Estimated learning time
    """
    
    def __init__(self, graph: Optional[CareerGraph] = None):
        """
        Initialize SkillGapAnalyzer.
        
        Args:
            graph: CareerGraph instance (uses global instance if not provided)
        """
        self.career_graph = graph or get_career_graph()
        self.graph = self.career_graph.graph
        self.skills_df = load_skills()
        self.path_finder = PathFinder(self.career_graph)
    
    def analyze_gap(
        self,
        current_skills: List[str],
        target_job_id: str
    ) -> Dict[str, Any]:
        """
        Analyze skill gap for reaching a target job.
        
        Args:
            current_skills: List of skills the user already has
            target_job_id: Target job ID
            
        Returns:
            Dictionary with skill gap analysis
        """
        if target_job_id not in self.graph:
            return {'error': f'Job not found: {target_job_id}'}
        
        target_node = self.graph.nodes[target_job_id]
        target_skills = set(target_node.get('skills', []))
        
        # Normalize skill names for comparison
        current_skills_normalized = {s.lower().strip() for s in current_skills}
        target_skills_normalized = {s.lower().strip() for s in target_skills}
        
        # Find matching and missing skills
        matching_skills = []
        missing_skills = []
        
        for skill in target_skills:
            skill_lower = skill.lower().strip()
            if skill_lower in current_skills_normalized:
                matching_skills.append(skill)
            else:
                missing_skills.append(skill)
        
        # Get detailed info for missing skills
        missing_skills_detail = self._get_skills_detail(missing_skills)
        
        # Calculate total learning time
        total_hours = sum(s.get('learning_hours', 0) for s in missing_skills_detail)
        
        return {
            'target_job': {
                'job_id': target_job_id,
                'title': target_node.get('title', ''),
                'level': target_node.get('level', 0),
                'department': target_node.get('department', ''),
                'required_skills': list(target_skills)
            },
            'analysis': {
                'total_required': len(target_skills),
                'skills_you_have': len(matching_skills),
                'skills_missing': len(missing_skills),
                'match_percentage': round(
                    len(matching_skills) / len(target_skills) * 100 
                    if target_skills else 100, 1
                )
            },
            'matching_skills': sorted(matching_skills),
            'missing_skills': missing_skills_detail,
            'learning_estimate': {
                'total_hours': total_hours,
                'weeks_part_time': round(total_hours / 10, 1),  # 10 hrs/week
                'weeks_full_time': round(total_hours / 40, 1)  # 40 hrs/week
            }
        }
    
    def analyze_path_gaps(
        self,
        current_role: str,
        target_role: str,
        current_skills: List[str]
    ) -> Dict[str, Any]:
        """
        Analyze skill gaps for entire career path.
        
        Args:
            current_role: Current job title
            target_role: Target job title
            current_skills: List of skills the user already has
            
        Returns:
            Dictionary with path and skill gap analysis for each step
        """
        # Find the path
        path_result = self.path_finder.find_shortest_path_by_title(
            current_role, target_role
        )
        
        if not path_result:
            return {
                'error': f'No path found from "{current_role}" to "{target_role}"',
                'suggestions': self._get_suggestions(current_role, target_role)
            }
        
        # Analyze gaps for each step
        steps_analysis = []
        cumulative_skills = set(s.lower().strip() for s in current_skills)
        
        for i, step in enumerate(path_result['steps']):
            if i == 0:
                # First step is current position
                steps_analysis.append({
                    'step': 1,
                    'job_id': step['job_id'],
                    'title': step['title'],
                    'is_current': True,
                    'skills_at_this_point': sorted(current_skills)
                })
                continue
            
            # Get required skills for transition
            transition = step.get('transition', {})
            required_skills = transition.get('required_skills', [])
            
            # Calculate gaps
            required_normalized = {s.lower().strip() for s in required_skills}
            
            missing = []
            have = []
            for skill in required_skills:
                if skill.lower().strip() in cumulative_skills:
                    have.append(skill)
                else:
                    missing.append(skill)
            
            # Get detailed info for missing skills
            missing_detail = self._get_skills_detail(missing)
            
            step_analysis = {
                'step': i + 1,
                'job_id': step['job_id'],
                'title': step['title'],
                'level': step['level'],
                'department': step['department'],
                'transition_from': path_result['steps'][i - 1]['title'],
                'probability': transition.get('probability', 0),
                'years_typical': transition.get('years_typical', 0),
                'required_skills': required_skills,
                'skills_you_have': sorted(have),
                'skills_missing': missing_detail,
                'match_percentage': round(
                    len(have) / len(required_skills) * 100 
                    if required_skills else 100, 1
                ),
                'learning_hours': sum(s.get('learning_hours', 0) for s in missing_detail)
            }
            
            steps_analysis.append(step_analysis)
            
            # Add acquired skills to cumulative set
            # Assume user learns required skills at each step
            cumulative_skills.update(required_normalized)
        
        # Calculate totals
        total_missing_skills = set()
        total_learning_hours = 0
        
        for step in steps_analysis[1:]:  # Skip current position
            for skill in step.get('skills_missing', []):
                skill_name = skill.get('name', '')
                if skill_name.lower() not in total_missing_skills:
                    total_missing_skills.add(skill_name.lower())
                    total_learning_hours += skill.get('learning_hours', 0)
        
        return {
            'path_summary': {
                'from': current_role,
                'to': target_role,
                'num_transitions': path_result['num_transitions'],
                'estimated_years': path_result['estimated_years'],
                'salary_growth': path_result['salary_progression']
            },
            'skill_summary': {
                'current_skills_count': len(current_skills),
                'total_unique_skills_needed': len(total_missing_skills),
                'total_learning_hours': total_learning_hours,
                'weeks_part_time': round(total_learning_hours / 10, 1),
                'weeks_full_time': round(total_learning_hours / 40, 1)
            },
            'steps': steps_analysis,
            'all_missing_skills': self._get_skills_detail(list(total_missing_skills))
        }
    
    def analyze_transition(
        self,
        from_job_id: str,
        to_job_id: str,
        current_skills: List[str]
    ) -> Dict[str, Any]:
        """
        Analyze skill gap for a single transition.
        
        Args:
            from_job_id: Source job ID
            to_job_id: Target job ID
            current_skills: Current skills list
            
        Returns:
            Dictionary with transition analysis
        """
        if not self.graph.has_edge(from_job_id, to_job_id):
            return {'error': f'No direct transition from {from_job_id} to {to_job_id}'}
        
        edge_data = self.graph.edges[from_job_id, to_job_id]
        from_node = self.graph.nodes[from_job_id]
        to_node = self.graph.nodes[to_job_id]
        
        required_skills = edge_data.get('required_skills', [])
        current_normalized = {s.lower().strip() for s in current_skills}
        
        have = []
        missing = []
        for skill in required_skills:
            if skill.lower().strip() in current_normalized:
                have.append(skill)
            else:
                missing.append(skill)
        
        missing_detail = self._get_skills_detail(missing)
        
        return {
            'from_job': {
                'job_id': from_job_id,
                'title': from_node.get('title', ''),
                'level': from_node.get('level', 0)
            },
            'to_job': {
                'job_id': to_job_id,
                'title': to_node.get('title', ''),
                'level': to_node.get('level', 0)
            },
            'transition': {
                'probability': edge_data.get('probability', 0),
                'years_typical': edge_data.get('years_typical', 0)
            },
            'required_skills': required_skills,
            'skills_you_have': sorted(have),
            'skills_missing': missing_detail,
            'readiness': {
                'match_percentage': round(
                    len(have) / len(required_skills) * 100 
                    if required_skills else 100, 1
                ),
                'learning_hours_needed': sum(
                    s.get('learning_hours', 0) for s in missing_detail
                )
            }
        }
    
    def _get_skills_detail(self, skill_names: List[str]) -> List[Dict[str, Any]]:
        """
        Get detailed information for a list of skills.
        
        Args:
            skill_names: List of skill names
            
        Returns:
            List of skill detail dictionaries
        """
        details = []
        
        for name in skill_names:
            skill_info = get_skill_by_name(self.skills_df, name)
            
            if skill_info:
                details.append({
                    'skill_id': skill_info.get('skill_id', ''),
                    'name': skill_info.get('name', name),
                    'category': skill_info.get('category', 'Other'),
                    'difficulty': skill_info.get('difficulty', 3),
                    'learning_hours': skill_info.get('learning_hours', 40),
                    'resources': parse_resources(skill_info.get('resources', ''))
                })
            else:
                # Skill not in database, provide defaults
                details.append({
                    'skill_id': '',
                    'name': name,
                    'category': 'Other',
                    'difficulty': 3,
                    'learning_hours': 40,
                    'resources': []
                })
        
        # Sort by difficulty (easier skills first)
        return sorted(details, key=lambda x: x['difficulty'])
    
    def _get_suggestions(
        self, 
        current_role: str, 
        target_role: str
    ) -> List[str]:
        """
        Get suggestions when path is not found.
        
        Args:
            current_role: Current job title
            target_role: Target job title
            
        Returns:
            List of suggestion strings
        """
        suggestions = []
        
        # Check if roles exist
        source = self.career_graph.get_node_by_title(current_role)
        target = self.career_graph.get_node_by_title(target_role)
        
        if not source:
            suggestions.append(f'Job "{current_role}" not found. Check available jobs.')
        if not target:
            suggestions.append(f'Job "{target_role}" not found. Check available jobs.')
        
        if source and target:
            # Both exist but no path
            source_dept = source[1].get('department', '')
            target_dept = target[1].get('department', '')
            
            if source_dept != target_dept:
                suggestions.append(
                    f'This involves a department change ({source_dept} → {target_dept}). '
                    'Consider intermediate roles that bridge departments.'
                )
            
            source_level = source[1].get('level', 0)
            target_level = target[1].get('level', 0)
            
            if target_level < source_level:
                suggestions.append(
                    'Target role is at a lower level. Career paths typically go forward.'
                )
        
        return suggestions
    
    def get_skill_recommendations(
        self,
        current_skills: List[str],
        career_goals: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Get skill recommendations based on current skills and career goals.
        
        Args:
            current_skills: Current skills list
            career_goals: Optional list of target job titles
            
        Returns:
            Dictionary with skill recommendations
        """
        current_normalized = {s.lower().strip() for s in current_skills}
        all_skills = self.skills_df['name'].tolist()
        
        # Find skills user doesn't have
        missing_skills = [
            s for s in all_skills 
            if s.lower().strip() not in current_normalized
        ]
        
        # If career goals specified, prioritize skills for those paths
        priority_skills = set()
        if career_goals:
            for goal in career_goals:
                target = self.career_graph.get_node_by_title(goal)
                if target:
                    target_skills = target[1].get('skills', [])
                    priority_skills.update(target_skills)
        
        # Get details and categorize
        priority_detail = []
        general_detail = []
        
        for skill_name in missing_skills:
            skill_info = get_skill_by_name(self.skills_df, skill_name)
            if skill_info:
                detail = {
                    'name': skill_info.get('name', skill_name),
                    'category': skill_info.get('category', 'Other'),
                    'difficulty': skill_info.get('difficulty', 3),
                    'learning_hours': skill_info.get('learning_hours', 40),
                    'resources': parse_resources(skill_info.get('resources', ''))[:2]
                }
                
                if skill_name.lower() in {s.lower() for s in priority_skills}:
                    priority_detail.append(detail)
                else:
                    general_detail.append(detail)
        
        # Sort by difficulty
        priority_detail.sort(key=lambda x: x['difficulty'])
        general_detail.sort(key=lambda x: x['difficulty'])
        
        return {
            'current_skill_count': len(current_skills),
            'priority_skills': priority_detail[:10],
            'suggested_skills': general_detail[:10],
            'career_goals': career_goals or []
        }


