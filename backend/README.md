# CareerGraph Backend

FastAPI-based backend for the Career Path Recommendation System.

## 🏗️ Architecture

```
backend/
├── app/
│   ├── main.py              # FastAPI entry point
│   ├── api/
│   │   ├── routes.py        # API endpoints
│   │   └── schemas.py       # Pydantic models
│   ├── core/
│   │   ├── graph_builder.py # Graph construction
│   │   ├── path_finder.py   # Dijkstra's algorithm
│   │   ├── skill_gap.py     # Skill gap analysis
│   │   └── resource_mapper.py
│   ├── data/                # CSV data files
│   │   ├── jobs.csv
│   │   ├── skills.csv
│   │   └── transitions.csv
│   └── utils/
│       └── loaders.py       # Data loaders
├── tests/
└── requirements.txt
```

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- pip

### Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Running the Server

```bash
# Development mode with auto-reload
uvicorn app.main:app --reload --port 8000

# Production mode
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI JSON: http://localhost:8000/openapi.json

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/graph` | Full graph data for visualization |
| POST | `/recommend-path` | Find optimal career path |
| POST | `/skill-gaps` | Analyze skill gaps |
| GET | `/jobs` | List all jobs |
| GET | `/jobs/{job_id}` | Get job details |
| GET | `/jobs/{job_id}/next` | Get next career steps |
| GET | `/skills` | List all skills |
| GET | `/skills/{name}` | Get skill details with resources |
| POST | `/learning-path` | Generate learning path |

## 🧮 Core Algorithms

### Graph Construction
- Jobs are nodes with attributes (title, level, department, skills)
- Transitions are directed edges with weights
- Edge weight = `(1 / probability) * (1 + years * 0.1)`

### Path Finding (Dijkstra's Algorithm)
```python
# Find shortest weighted path
path = nx.dijkstra_path(graph, source, target, weight='weight')
```

### Skill Gap Analysis
```python
# For each transition step:
missing_skills = required_skills - user_skills
```

## 🧪 Testing

```bash
# Run tests
pytest

# With coverage
pytest --cov=app tests/
```

## 📊 Data Format

### jobs.csv
```csv
job_id,title,level,department,description,avg_salary
J001,Junior Developer,1,Engineering,Entry-level...,65000
```

### skills.csv
```csv
skill_id,name,category,difficulty,learning_hours,resources
S001,Python,Programming,2,100,"Course|https://..."
```

### transitions.csv
```csv
from_job_id,to_job_id,probability,years_typical,required_skills
J001,J002,0.85,2,"Python,JavaScript,Git"
```

## 🔧 Configuration

Environment variables:
- `LOG_LEVEL`: Logging level (default: INFO)
- `CORS_ORIGINS`: Allowed origins (comma-separated)

## 📝 License

MIT License


