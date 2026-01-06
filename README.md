# 🚀 CareerGraph

> A Graph-Based Career Path Recommendation System

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18+-61DAFB.svg)](https://reactjs.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 📖 Overview

CareerGraph is an intelligent career navigation platform that models professional progression as a directed weighted graph. It helps professionals visualize potential career paths, identify skill gaps, and discover learning resources to achieve their career goals.

### ✨ Key Features

- **🗺️ Career Path Visualization**: Interactive graph showing all possible career transitions
- **🎯 Optimal Path Finding**: Uses Dijkstra's algorithm to find the most efficient career path
- **📊 Skill Gap Analysis**: Identifies missing skills between current and target roles
- **📚 Learning Resources**: Recommends courses and resources for skill acquisition
- **🔍 Interactive Exploration**: Zoom, pan, and explore career possibilities

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Frontend (React)                         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │ Career Form │  │ Graph View  │  │   Skill Gap Panel       │  │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘  │
└───────────────────────────┬─────────────────────────────────────┘
                            │ REST API (JSON)
┌───────────────────────────▼─────────────────────────────────────┐
│                      Backend (FastAPI)                           │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │ Graph Build │  │ Path Finder │  │   Resource Mapper       │  │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘  │
│                            │                                     │
│  ┌─────────────────────────▼─────────────────────────────────┐  │
│  │              NetworkX Graph (In-Memory)                    │  │
│  │         Jobs=Nodes │ Transitions=Edges │ Skills=Attrs      │  │
│  └────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

## 🛠️ Tech Stack

### Backend
| Technology | Purpose |
|------------|---------|
| Python 3.10+ | Core language |
| FastAPI | REST API framework |
| NetworkX | Graph algorithms |
| Pandas/NumPy | Data processing |
| Pydantic | Schema validation |

### Frontend
| Technology | Purpose |
|------------|---------|
| React 18 | UI framework |
| Vite | Build tool |
| react-force-graph | Graph visualization |
| Tailwind CSS | Styling |
| Axios | HTTP client |

### Infrastructure
| Technology | Purpose |
|------------|---------|
| Docker | Containerization |
| Docker Compose | Multi-container orchestration |

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- OR Python 3.10+ and Node.js 18+

### Option 1: Docker (Recommended)

```bash
# Clone the repository
git clone https://github.com/baniyalol/CareerPathRecom.git
cd careergraph

# Start all services
docker-compose up --build

# Access the application
# Frontend: http://localhost:3001
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Option 2: Local Development

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## 📁 Project Structure

```
careergraph/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entrypoint
│   │   ├── api/
│   │   │   ├── routes.py        # API endpoints
│   │   │   └── schemas.py       # Pydantic models
│   │   ├── core/
│   │   │   ├── graph_builder.py # Graph construction
│   │   │   ├── path_finder.py   # Dijkstra's algorithm
│   │   │   ├── skill_gap.py     # Skill gap analysis
│   │   │   └── resource_mapper.py
│   │   ├── data/                # CSV datasets
│   │   └── utils/
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/          # React components
│   │   ├── pages/               # Page components
│   │   ├── api/                 # API client
│   │   └── styles/
│   └── package.json
├── docs/
│   ├── architecture.md
│   └── algorithms.md
├── docker/
├── docker-compose.yml
└── README.md
```

## 📸 Screenshots

<details>
<summary>Click to view screenshots</summary>

### Landing Page
![Landing Page](docs/screenshots/landing.png)

### Career Graph Visualization
![Graph View](docs/screenshots/graph.png)

### Skill Gap Analysis
![Skill Gap](docs/screenshots/skillgap.png)

</details>

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/graph` | Get full career graph data |
| POST | `/recommend-path` | Find optimal career path |
| POST | `/skill-gaps` | Analyze skill gaps |
| GET | `/jobs` | List all available jobs |
| GET | `/skills` | List all skills |

### Example Request

```bash
curl -X POST "http://localhost:8000/recommend-path" \
  -H "Content-Type: application/json" \
  -d '{
    "current_role": "Junior Developer",
    "target_role": "Engineering Manager",
    "current_skills": ["Python", "JavaScript"]
  }'
```

## 🧮 Algorithms

### Career Path Finding
Uses **Dijkstra's shortest path algorithm** where:
- **Nodes** = Job positions
- **Edges** = Career transitions
- **Weights** = Inverse of transition probability (lower = easier transition)

### Skill Gap Analysis
For each step in the career path:
```
skill_gap = target_role_skills - current_skills
```

Resources are mapped to each missing skill for learning recommendations.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👤 Author

**Swyam Gupta**
- GitHub: [@baniyalol](https://github.com/baniyalol)

---

<p align="center">
  Made with ❤️ for career growth
</p>


