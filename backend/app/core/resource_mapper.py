"""
Resource Mapper Module for CareerGraph.
Maps learning resources to skills for career development.
"""

from typing import Dict, List, Any, Optional
import logging
import pandas as pd

from ..utils.loaders import load_skills, parse_resources, get_skill_by_name

logger = logging.getLogger(__name__)


class ResourceMapper:
    """
    Maps and recommends learning resources for skill development.
    
    Provides curated resources for each skill, organized by:
    - Skill category
    - Difficulty level
    - Learning time
    """
    
    def __init__(self):
        """Initialize ResourceMapper with skills data."""
        self.skills_df = load_skills()
        self._resource_cache: Dict[str, List[Dict]] = {}
        self._build_cache()
    
    def _build_cache(self) -> None:
        """Build resource cache for quick lookups."""
        for _, skill in self.skills_df.iterrows():
            skill_name = skill['name'].lower()
            resources = parse_resources(skill.get('resources', ''))
            self._resource_cache[skill_name] = resources
    
    def get_resources_for_skill(
        self, 
        skill_name: str
    ) -> Optional[Dict[str, Any]]:
        """
        Get learning resources for a specific skill.
        
        Args:
            skill_name: Name of the skill
            
        Returns:
            Dictionary with skill info and resources, or None
        """
        skill_info = get_skill_by_name(self.skills_df, skill_name)
        
        if not skill_info:
            return None
        
        return {
            'skill_id': skill_info.get('skill_id', ''),
            'name': skill_info.get('name', skill_name),
            'category': skill_info.get('category', 'Other'),
            'difficulty': skill_info.get('difficulty', 3),
            'learning_hours': skill_info.get('learning_hours', 40),
            'difficulty_label': self._get_difficulty_label(
                skill_info.get('difficulty', 3)
            ),
            'resources': parse_resources(skill_info.get('resources', ''))
        }
    
    def get_resources_for_skills(
        self, 
        skill_names: List[str]
    ) -> List[Dict[str, Any]]:
        """
        Get resources for multiple skills.
        
        Args:
            skill_names: List of skill names
            
        Returns:
            List of skill resource dictionaries
        """
        results = []
        for name in skill_names:
            resource = self.get_resources_for_skill(name)
            if resource:
                results.append(resource)
            else:
                # Return placeholder for unknown skills
                results.append({
                    'name': name,
                    'category': 'Other',
                    'difficulty': 3,
                    'learning_hours': 40,
                    'difficulty_label': 'Intermediate',
                    'resources': []
                })
        
        return results
    
    def get_learning_path(
        self, 
        skill_names: List[str]
    ) -> Dict[str, Any]:
        """
        Create an optimized learning path for a set of skills.
        
        Orders skills by:
        1. Prerequisites (easier skills first)
        2. Category grouping
        3. Difficulty progression
        
        Args:
            skill_names: List of skills to learn
            
        Returns:
            Dictionary with learning path details
        """
        skills_detail = self.get_resources_for_skills(skill_names)
        
        # Group by category
        by_category: Dict[str, List] = {}
        for skill in skills_detail:
            cat = skill.get('category', 'Other')
            if cat not in by_category:
                by_category[cat] = []
            by_category[cat].append(skill)
        
        # Sort each category by difficulty
        for cat in by_category:
            by_category[cat].sort(key=lambda x: x.get('difficulty', 3))
        
        # Build learning path with phases
        phases = []
        phase_num = 1
        
        # Define category order (fundamentals first)
        category_order = [
            'Tools', 'Programming', 'Frontend', 'Backend', 
            'Data', 'DevOps', 'Cloud', 'Architecture', 
            'Data Science', 'Management', 'Design', 'Communication', 
            'Product', 'Other'
        ]
        
        for category in category_order:
            if category in by_category:
                skills_in_cat = by_category[category]
                phase_hours = sum(s.get('learning_hours', 0) for s in skills_in_cat)
                
                phases.append({
                    'phase': phase_num,
                    'category': category,
                    'skills': skills_in_cat,
                    'total_hours': phase_hours,
                    'estimated_weeks': round(phase_hours / 10, 1)
                })
                phase_num += 1
        
        # Add any remaining categories
        for category, skills_list in by_category.items():
            if category not in category_order:
                phase_hours = sum(s.get('learning_hours', 0) for s in skills_list)
                phases.append({
                    'phase': phase_num,
                    'category': category,
                    'skills': skills_list,
                    'total_hours': phase_hours,
                    'estimated_weeks': round(phase_hours / 10, 1)
                })
                phase_num += 1
        
        total_hours = sum(p['total_hours'] for p in phases)
        
        return {
            'total_skills': len(skill_names),
            'total_hours': total_hours,
            'total_weeks_part_time': round(total_hours / 10, 1),
            'total_weeks_full_time': round(total_hours / 40, 1),
            'phases': phases
        }
    
    def get_resources_by_category(
        self, 
        category: str
    ) -> List[Dict[str, Any]]:
        """
        Get all skills and resources in a category.
        
        Args:
            category: Category name (case-insensitive)
            
        Returns:
            List of skill resource dictionaries
        """
        category_lower = category.lower()
        results = []
        
        for _, skill in self.skills_df.iterrows():
            if skill['category'].lower() == category_lower:
                results.append({
                    'skill_id': skill.get('skill_id', ''),
                    'name': skill.get('name', ''),
                    'difficulty': skill.get('difficulty', 3),
                    'learning_hours': skill.get('learning_hours', 40),
                    'difficulty_label': self._get_difficulty_label(
                        skill.get('difficulty', 3)
                    ),
                    'resources': parse_resources(skill.get('resources', ''))
                })
        
        return sorted(results, key=lambda x: x['difficulty'])
    
    def get_all_categories(self) -> List[Dict[str, Any]]:
        """
        Get all skill categories with counts.
        
        Returns:
            List of category dictionaries
        """
        categories = self.skills_df.groupby('category').agg({
            'skill_id': 'count',
            'learning_hours': 'sum'
        }).reset_index()
        
        return [
            {
                'name': row['category'],
                'skill_count': int(row['skill_id']),
                'total_hours': int(row['learning_hours'])
            }
            for _, row in categories.iterrows()
        ]
    
    def search_resources(
        self, 
        query: str
    ) -> List[Dict[str, Any]]:
        """
        Search for skills and resources by keyword.
        
        Args:
            query: Search query
            
        Returns:
            List of matching skill resource dictionaries
        """
        query_lower = query.lower()
        results = []
        
        for _, skill in self.skills_df.iterrows():
            # Search in name, category, and resources
            name = skill.get('name', '').lower()
            category = skill.get('category', '').lower()
            resources_str = skill.get('resources', '').lower()
            
            if (query_lower in name or 
                query_lower in category or 
                query_lower in resources_str):
                results.append({
                    'skill_id': skill.get('skill_id', ''),
                    'name': skill.get('name', ''),
                    'category': skill.get('category', ''),
                    'difficulty': skill.get('difficulty', 3),
                    'learning_hours': skill.get('learning_hours', 40),
                    'resources': parse_resources(skill.get('resources', ''))
                })
        
        return results
    
    def _get_difficulty_label(self, difficulty: int) -> str:
        """Convert difficulty number to label."""
        labels = {
            1: 'Beginner',
            2: 'Easy',
            3: 'Intermediate',
            4: 'Advanced',
            5: 'Expert'
        }
        return labels.get(difficulty, 'Intermediate')
    
    def get_quick_wins(
        self, 
        skill_names: List[str], 
        max_hours: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Get skills that can be learned quickly (quick wins).
        
        Args:
            skill_names: Skills to filter
            max_hours: Maximum learning hours
            
        Returns:
            List of quick-win skill resources
        """
        all_resources = self.get_resources_for_skills(skill_names)
        
        quick_wins = [
            r for r in all_resources 
            if r.get('learning_hours', 100) <= max_hours
        ]
        
        return sorted(quick_wins, key=lambda x: x.get('learning_hours', 0))


# Global instance
_resource_mapper: Optional[ResourceMapper] = None


def get_resource_mapper() -> ResourceMapper:
    """Get cached ResourceMapper instance."""
    global _resource_mapper
    
    if _resource_mapper is None:
        _resource_mapper = ResourceMapper()
    
    return _resource_mapper


