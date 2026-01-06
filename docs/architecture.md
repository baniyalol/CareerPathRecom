# CareerGraph Architecture

## Overview

CareerGraph is a full-stack application that models career progression as a directed weighted graph. It provides optimal career path recommendations using graph algorithms and identifies skill gaps for professional development.

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                              CLIENT                                  │
│                                                                      │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │                    React Frontend (Vite)                     │   │
│  │  ┌─────────────┐ ┌─────────────┐ ┌──────────────────────┐   │   │
│  │  │   Navbar    │ │ Career Form │ │   Graph Visualization │   │   │
│  │  └─────────────┘ └─────────────┘ └──────────────────────┘   │   │
│  │  ┌─────────────┐ ┌─────────────┐ ┌──────────────────────┐   │   │
│  │  │ Path Steps  │ │  Skill Gap  │ │    Landing Hero      │   │   │
│  │  └─────────────┘ └─────────────┘ └──────────────────────┘   │   │
│  │                        │                                     │   │
│  │                 API Client (Axios)                           │   │
│  └────────────────────────┼─────────────────────────────────────┘   │
│                           │                                          │
└───────────────────────────┼──────────────────────────────────────────┘
                            │
                   REST API (JSON)
                            │
┌───────────────────────────┼──────────────────────────────────────────┐
│                           ▼                                          │
│                        SERVER                                        │
│                                                                      │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │                  FastAPI Backend                             │   │
│  │                                                               │   │
│  │  ┌─────────────────────────────────────────────────────┐    │   │
│  │  │                    API Layer                         │    │   │
│  │  │  routes.py (endpoints) │ schemas.py (Pydantic)      │    │   │
│  │  └────────────────────────┼────────────────────────────┘    │   │
│  │                           │                                  │   │
│  │  ┌────────────────────────┼────────────────────────────┐    │   │
│  │  │                   Core Layer                         │    │   │
│  │  │  ┌─────────────┐ ┌─────────────┐ ┌──────────────┐   │    │   │
│  │  │  │ GraphBuilder│ │ PathFinder  │ │ SkillGap     │   │    │   │
│  │  │  │ (NetworkX)  │ │ (Dijkstra)  │ │ Analyzer     │   │    │   │
│  │  │  └─────────────┘ └─────────────┘ └──────────────┘   │    │   │
│  │  │  ┌─────────────────────────────────────────────┐    │    │   │
│  │  │  │           ResourceMapper                     │    │    │   │
│  │  │  └─────────────────────────────────────────────┘    │    │   │
│  │  └────────────────────────┼────────────────────────────┘    │   │
│  │                           │                                  │   │
│  │  ┌────────────────────────┼────────────────────────────┐    │   │
│  │  │                  Data Layer                          │    │   │
│  │  │  ┌─────────┐  ┌─────────────┐  ┌─────────────────┐  │    │   │
│  │  │  │jobs.csv │  │ skills.csv  │  │ transitions.csv │  │    │   │
│  │  │  └─────────┘  └─────────────┘  └─────────────────┘  │    │   │
│  │  └─────────────────────────────────────────────────────┘    │   │
│  │                                                               │   │
│  └───────────────────────────────────────────────────────────────┘   │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
```

## Component Details

### Frontend

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Framework** | React 18 + Vite | Modern, fast UI development |
| **Styling** | Tailwind CSS | Utility-first CSS framework |
| **Visualization** | react-force-graph-2d | Interactive graph rendering |
| **Forms** | react-select | Enhanced dropdown components |
| **HTTP Client** | Axios | API communication |

### Backend

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Framework** | FastAPI | High-performance async API |
| **Graph Engine** | NetworkX | Graph construction & algorithms |
| **Data Processing** | Pandas, NumPy | CSV loading & manipulation |
| **Validation** | Pydantic | Request/response schemas |

## Data Model

### Graph Structure

```
Career Graph = (V, E, W)

Where:
  V = Set of job positions (nodes)
  E = Set of career transitions (directed edges)
  W = Edge weights (transition difficulty)
```

### Node (Job) Attributes

```python
{
    "job_id": "J001",
    "title": "Junior Developer",
    "level": 1,                    # Career level (1-8)
    "department": "Engineering",
    "description": "Entry-level...",
    "avg_salary": 65000,
    "skills": ["Python", "Git"]    # Associated skills
}
```

### Edge (Transition) Attributes

```python
{
    "from_job_id": "J001",
    "to_job_id": "J002",
    "probability": 0.85,           # Transition success rate
    "years_typical": 2,            # Typical duration
    "required_skills": ["Python", "JavaScript"],
    "weight": 1.4                  # Calculated weight
}
```

### Weight Calculation

```python
weight = (1 / probability) * (1 + years_typical * 0.1)
```

Lower weight = easier/preferred transition

## API Design

### REST Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/health` | Service health check |
| GET | `/graph` | Full graph data for visualization |
| POST | `/recommend-path` | Find optimal career path |
| POST | `/skill-gaps` | Analyze skill gaps |
| GET | `/jobs` | List all jobs |
| GET | `/skills` | List all skills |

### Request/Response Flow

```
1. User Input → React Form
2. Form Submit → API Client (axios)
3. POST /recommend-path → FastAPI Router
4. Request Validation → Pydantic Schema
5. PathFinder.find_shortest_path() → Dijkstra's Algorithm
6. SkillGapAnalyzer.analyze_path_gaps() → Gap Computation
7. Response Assembly → Pydantic Schema
8. JSON Response → React App
9. State Update → UI Re-render
```

## Caching Strategy

### Graph Cache (In-Memory)

```python
# Global singleton pattern
_career_graph: Optional[CareerGraph] = None

def get_career_graph() -> CareerGraph:
    global _career_graph
    if _career_graph is None:
        _career_graph = CareerGraph()
        _career_graph.build()
    return _career_graph
```

Benefits:
- Graph built once at startup
- All requests share the same graph instance
- Zero database queries for graph operations

## Deployment Architecture

### Docker Compose

```yaml
services:
  backend:      # FastAPI on port 8000
  frontend:     # Nginx serving React on port 3001
```

### Production Considerations

1. **Horizontal Scaling**: Stateless backend allows multiple instances
2. **Load Balancing**: Nginx can distribute frontend requests
3. **Health Checks**: Both services have health endpoints
4. **Caching**: Add Redis for session/query caching if needed

## Security Considerations

- CORS configured for allowed origins
- Input validation via Pydantic schemas
- No sensitive data in graph (public career data)
- Prepared for OAuth 2.0 integration (LinkedIn-ready)

## Future Enhancements

1. **Database Integration**: PostgreSQL for persistent data
2. **User Accounts**: Personal skill profiles
3. **ML Enhancement**: Collaborative filtering for recommendations
4. **Real-time Updates**: WebSocket for live graph updates
5. **Analytics**: Usage tracking and path popularity


