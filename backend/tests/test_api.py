"""
Tests for CareerGraph API endpoints.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.core import get_career_graph, reset_career_graph


@pytest.fixture(scope="module")
def client():
    """Create test client."""
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="module", autouse=True)
def setup_graph():
    """Ensure graph is loaded before tests."""
    reset_career_graph()
    get_career_graph()
    yield
    reset_career_graph()


class TestHealthEndpoint:
    """Tests for health check endpoint."""
    
    def test_health_check(self, client):
        """Test health endpoint returns healthy status."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["graph_loaded"] is True


class TestGraphEndpoint:
    """Tests for graph data endpoint."""
    
    def test_get_graph(self, client):
        """Test graph endpoint returns valid data."""
        response = client.get("/graph")
        assert response.status_code == 200
        data = response.json()
        
        assert "nodes" in data
        assert "links" in data
        assert "stats" in data
        assert len(data["nodes"]) > 0
        assert len(data["links"]) > 0
    
    def test_graph_node_structure(self, client):
        """Test graph nodes have required fields."""
        response = client.get("/graph")
        data = response.json()
        
        node = data["nodes"][0]
        assert "id" in node
        assert "title" in node
        assert "level" in node
        assert "department" in node


class TestPathEndpoints:
    """Tests for career path endpoints."""
    
    def test_recommend_path(self, client):
        """Test path recommendation endpoint."""
        response = client.post("/recommend-path", json={
            "current_role": "Junior Developer",
            "target_role": "Senior Developer",
            "current_skills": ["Python", "Git"]
        })
        assert response.status_code == 200
        data = response.json()
        
        assert "path_summary" in data
        assert "steps" in data
    
    def test_recommend_path_not_found(self, client):
        """Test path not found error."""
        response = client.post("/recommend-path", json={
            "current_role": "Nonexistent Job",
            "target_role": "Senior Developer",
            "current_skills": []
        })
        assert response.status_code == 404
    
    def test_find_path_by_id(self, client):
        """Test finding path by job IDs."""
        response = client.get("/path/J001/J003")
        assert response.status_code == 200
        data = response.json()
        
        assert "path" in data
        assert "steps" in data


class TestSkillGapsEndpoint:
    """Tests for skill gap analysis endpoint."""
    
    def test_analyze_skill_gaps(self, client):
        """Test skill gap analysis."""
        response = client.post("/skill-gaps", json={
            "current_role": "Junior Developer",
            "target_role": "Senior Developer",
            "current_skills": ["Python", "JavaScript"]
        })
        assert response.status_code == 200
        data = response.json()
        
        assert "target_job" in data
        assert "analysis" in data
        assert "missing_skills" in data


class TestJobsEndpoints:
    """Tests for jobs endpoints."""
    
    def test_list_jobs(self, client):
        """Test listing all jobs."""
        response = client.get("/jobs")
        assert response.status_code == 200
        data = response.json()
        
        assert "jobs" in data
        assert "total" in data
        assert data["total"] > 0
    
    def test_filter_jobs_by_department(self, client):
        """Test filtering jobs by department."""
        response = client.get("/jobs?department=Engineering")
        assert response.status_code == 200
        data = response.json()
        
        for job in data["jobs"]:
            assert job["department"] == "Engineering"
    
    def test_get_job_details(self, client):
        """Test getting job details."""
        response = client.get("/jobs/J001")
        assert response.status_code == 200
        data = response.json()
        
        assert data["title"] == "Junior Developer"
    
    def test_get_next_positions(self, client):
        """Test getting next career positions."""
        response = client.get("/jobs/J001/next")
        assert response.status_code == 200
        data = response.json()
        
        assert "next_positions" in data
        assert data["count"] > 0


class TestSkillsEndpoints:
    """Tests for skills endpoints."""
    
    def test_list_skills(self, client):
        """Test listing all skills."""
        response = client.get("/skills")
        assert response.status_code == 200
        data = response.json()
        
        assert "skills" in data
        assert data["total"] > 0
    
    def test_get_skill_details(self, client):
        """Test getting skill details."""
        response = client.get("/skills/Python")
        assert response.status_code == 200
        data = response.json()
        
        assert data["name"] == "Python"
        assert "resources" in data
    
    def test_list_categories(self, client):
        """Test listing skill categories."""
        response = client.get("/categories")
        assert response.status_code == 200
        data = response.json()
        
        assert "categories" in data


class TestSearchEndpoints:
    """Tests for search endpoints."""
    
    def test_search_jobs(self, client):
        """Test job search."""
        response = client.get("/search/jobs?q=developer")
        assert response.status_code == 200
        data = response.json()
        
        assert "results" in data
        assert data["count"] > 0
    
    def test_search_skills(self, client):
        """Test skill search."""
        response = client.get("/search/skills?q=python")
        assert response.status_code == 200
        data = response.json()
        
        assert "results" in data


class TestLearningPath:
    """Tests for learning path endpoint."""
    
    def test_generate_learning_path(self, client):
        """Test learning path generation."""
        response = client.post("/learning-path", json={
            "skills": ["Python", "React", "Docker"]
        })
        assert response.status_code == 200
        data = response.json()
        
        assert "phases" in data
        assert "total_hours" in data


