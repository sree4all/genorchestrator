# Deployment Guide

## Docker Deployment

### Prerequisites

- Docker and Docker Compose
- API keys for providers

### Steps

1. Clone the repository:
```bash
git clone <repository-url>
cd genorchestrator
```

2. Copy environment file:
```bash
cp env.example .env
```

3. Update `.env` with your API keys:
```bash
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=...
```

4. Start services:
```bash
docker-compose -f docker/docker-compose.yml up -d
```

5. Run migrations:
```bash
docker-compose -f docker/docker-compose.yml exec api alembic upgrade head
```

6. Access the API:
```
http://localhost:8000
```

## Manual Deployment

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up database:
```bash
# Create database
createdb genorchestrator

# Run migrations
alembic upgrade head
```

3. Start server:
```bash
uvicorn src.api.main:app --host 0.0.0.0 --port 8000
```
