# EVGG - Educational Vertical GenAI Governance

[![Docker](https://img.shields.io/badge/Docker-Ready-blue)](https://www.docker.com/)
[![Python](https://img.shields.io/badge/Python-3.11+-green)](https://www.python.org/)
[![Next.js](https://img.shields.io/badge/Next.js-14-black)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.128-teal)](https://fastapi.tiangolo.com/)

A production-ready governance platform for GenAI usage in educational settings. Features policy enforcement, conflict detection, privacy ledger, and course-level audit trails.

## 📋 Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Development Setup](#development-setup)
- [Environment Variables](#environment-variables)
- [Running Tests](#running-tests)
- [Deployment](#deployment)
- [Project Structure](#project-structure)
- [API Documentation](#api-documentation)
- [Contributing](#contributing)
- [License](#license)

## ✨ Features

- **Policy Decision Engine**: Real-time evaluation of GenAI usage against institutional policies
- **Conflict Detection**: Automated detection of contradictions across multi-level policy hierarchies
- **Privacy Ledger**: K-anonymous aggregate tracking of AI usage patterns
- **Audit System**: Comprehensive logging with course-level access control
- **RAG-Powered Q&A**: Policy question answering using retrieval-augmented generation
- **Role-Based Access**: Support for students, instructors, and administrators
- **Docker Compose**: Complete multi-container stack with PostgreSQL

## 🏗️ Architecture

```
┌─────────────────┐      ┌──────────────────┐      ┌────────────────┐
│  Next.js        │ ───> │  FastAPI         │ ───> │  PostgreSQL    │
│  Frontend       │      │  Backend API     │      │  Database      │
│  (Port 3000)    │      │  (Port 8000)     │      │  (Port 5432)   │
└─────────────────┘      └──────────────────┘      └────────────────┘
                                 │
                                 ├─> Policy Decision Engine
                                 ├─> Conflict Detector
                                 ├─> Privacy Ledger
                                 └─> Audit Logger
```

## 📦 Prerequisites

### Required

- **Docker** & **Docker Compose** (v2.20+)
- **Node.js** 20+ with **pnpm** (for local frontend development)
- **Python** 3.11+ (for local backend development)
- **PostgreSQL** 15+ (if running locally without Docker)

### Optional

- **Git** (for version control)
- **GitHub CLI** (`gh`) for easier repo management

## 🚀 Quick Start

### Using Docker Compose (Recommended)

```bash
# 1. Clone the repository
git clone https://github.com/contact-shreyas/evgg.git
cd evgg

# 2. Copy environment template and configure
cp .env.example .env
# Edit .env with your actual values (see Environment Variables section)

# 3. Start all services
docker-compose up --build -d

# 4. Verify health
curl http://localhost:8000/health
# Expected: {"status":"ok","version":"1.0.0"}

# 5. Open the application
# Frontend: http://localhost:3000
# API Docs: http://localhost:8000/docs
```

**Services will be running:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- PostgreSQL: localhost:5432

### Stop Services

```bash
docker-compose down       # Stop containers
docker-compose down -v    # Stop and remove volumes (clears database)
```

## 💻 Development Setup

### Backend (Python/FastAPI)

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install --upgrade pip
pip install -e .

# Configure environment
cp .env.example .env
# Edit .env with local DATABASE_URL

# Run database migrations
alembic upgrade head

# Start development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Backend API available at:** http://localhost:8000

### Frontend (Next.js)

```bash
cd frontend

# Install dependencies
pnpm install

# Configure environment
cp .env.example .env.local
# Set NEXT_PUBLIC_API_URL=http://localhost:8000

# Start development server
pnpm dev
```

**Frontend available at:** http://localhost:3000

## 🔐 Environment Variables

### Required Variables

Create a `.env` file in the project root (copy from `.env.example`):

```bash
# Database
DB_USER=user
DB_PASSWORD=your-secure-password-here
DATABASE_URL=postgresql://user:your-secure-password-here@postgres:5432/evgg

# API Keys
OPENAI_API_KEY=sk-your-openai-api-key-here  # For RAG features

# Security
JWT_SECRET=your-super-secret-jwt-key-min-32-chars

# Application
DEBUG=false
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000
RATE_LIMIT_PER_MINUTE=100
```

### Important Notes

- **NEVER** commit `.env` to version control
- `.env.example` contains safe placeholder values
- In production, use strong random values for `JWT_SECRET` (32+ characters)
- `OPENAI_API_KEY` is optional; RAG features will be disabled without it
- Restrict `ALLOWED_ORIGINS` to your institution's domains in production

## 🧪 Running Tests

### Backend Tests

```bash
cd backend

# Run all tests
pytest

# With coverage report
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_policy_decision_engine.py -v
```

**Expected:** 23 tests passing

### Frontend Tests

```bash
cd frontend

# Run unit tests
pnpm test

# With UI
pnpm test:ui

# Coverage
pnpm test:coverage
```

## 📦 Deployment

### Production Docker Build

```bash
# Build production images
docker-compose -f docker-compose.yml build

# Push to registry (configure your registry)
docker tag evgg-backend:latest your-registry/evgg-backend:latest
docker push your-registry/evgg-backend:latest
```

### Environment-Specific Configuration

For production:
1. Set `DEBUG=false`
2. Use strong random `JWT_SECRET` (32+ chars)
3. Set `FORCE_HTTPS=true`
4. Restrict `ALLOWED_ORIGINS` to your domain
5. Enable `JSON_LOGGING=true` for structured logs
6. Set `LOG_LEVEL=WARNING` or `ERROR`

### Health Checks

```bash
# Backend health
curl http://localhost:8000/health

# Database connectivity
docker exec evgg_postgres pg_isready -U user -d evgg

# Container status
docker-compose ps
```

## 📁 Project Structure

```
evgg/
├── backend/                 # Python/FastAPI backend
│   ├── app/
│   │   ├── main.py         # FastAPI application
│   │   ├── config.py       # Configuration management
│   │   ├── routers/        # API endpoints
│   │   │   ├── audit.py
│   │   │   └── enforcement.py
│   │   ├── services/       # Business logic
│   │   │   ├── policy_decision_engine.py
│   │   │   ├── conflict_detection.py
│   │   │   └── privacy_ledger.py
│   │   ├── models/         # SQLAlchemy models
│   │   └── schemas/        # Pydantic schemas
│   ├── tests/              # Pytest test suite
│   ├── pyproject.toml      # Python dependencies
│   └── Dockerfile
│
├── frontend/               # Next.js frontend
│   ├── src/
│   │   ├── pages/
│   │   │   ├── index.tsx   # Main dashboard
│   │   │   └── _app.tsx
│   │   ├── components/     # React components
│   │   └── lib/            # Utilities & schemas
│   ├── package.json        # Node dependencies
│   └── Dockerfile
│
├── docker-compose.yml      # Multi-container orchestration
├── .env.example            # Environment template
├── .gitignore             # Git ignore rules
└── README.md              # This file
```

## 📚 API Documentation

### Interactive API Docs

Once the backend is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

```
POST   /api/enforcement/evaluate        # Evaluate policy compliance
POST   /api/enforcement/detect-conflicts # Detect policy conflicts
GET    /api/audit/logs                  # Retrieve audit logs
POST   /api/privacy/log-usage           # Log AI usage (k-anonymous)
GET    /api/privacy/aggregates          # Get usage statistics
GET    /health                          # Health check
```

## 🧑‍💻 Development Workflow

1. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make changes** and test locally
   ```bash
   # Backend
   cd backend && pytest
   
   # Frontend
   cd frontend && pnpm test
   ```

3. **Lint and format**
   ```bash
   # Python (backend)
   black app/ tests/
   flake8 app/ tests/
   
   # TypeScript (frontend)
   pnpm lint
   pnpm format
   ```

4. **Commit and push**
   ```bash
   git add .
   git commit -m "feat: add new feature"
   git push origin feature/your-feature-name
   ```

5. **Create Pull Request** on GitHub

## 🔒 Security Considerations

- All secrets must be stored in `.env` (never commit!)
- JWT tokens expire after `SESSION_TIMEOUT` seconds
- Rate limiting prevents abuse (configurable per endpoint)
- CORS origins are strictly validated
- Database credentials use environment variables
- Docker containers run as non-root users

## 📝 License

MIT License - see LICENSE file for details

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Ensure all tests pass
5. Submit a pull request

## 📞 Support

For issues or questions:
- **GitHub Issues**: https://github.com/contact-shreyas/evgg/issues
- **Documentation**: See `docs/` folder
- **Email**: [Your contact email]

## 🙏 Acknowledgments

Built with:
- [FastAPI](https://fastapi.tiangolo.com/) - Backend framework
- [Next.js](https://nextjs.org/) - Frontend framework
- [PostgreSQL](https://www.postgresql.org/) - Database
- [Docker](https://www.docker.com/) - Containerization
- [Pydantic](https://pydantic.dev/) - Data validation

---

**Last Updated:** January 2026  
**Version:** 1.0.0
