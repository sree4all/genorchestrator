# Quick Start Guide

Get GenOrchestrator running in 5 minutes.

## Prerequisites

- ✅ Python 3.11+ installed
- ✅ Docker installed (recommended)
- ✅ At least one provider API key

## 5-Minute Setup

### 1. Start Infrastructure

```bash
cd docker
docker-compose up -d db redis
cd ..
```

### 2. Configure Environment

```bash
cp env.example .env
# Edit .env with your API keys
```

**Minimum `.env` settings:**
```bash
DATABASE_URL=postgresql+asyncpg://genorchestrator:password@localhost:5432/genorchestrator
REDIS_URL=redis://localhost:6379/0
OPENAI_API_KEY=sk-your-key-here
JWT_SECRET=your-32-char-secret-here
API_KEY_ENCRYPTION_KEY=your-32-char-key-here!!
```

### 3. Setup Python

```bash
python -m venv venv
venv\Scripts\Activate.ps1  # Windows PowerShell
# source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
```

### 4. Initialize Database

```bash
alembic upgrade head
python scripts/create_user.py admin@example.com --admin
python scripts/setup_providers.py
# Save the API key displayed!
```

### 5. Start Server

```bash
uvicorn src.api.main:app --reload
```

### 6. Test

```bash
# Health check
curl http://localhost:8000/health

# Test API (PowerShell)
.\scripts\test_api.ps1 -ApiKey "YOUR_API_KEY"
```

## Essential Commands

```bash
# Start services
docker-compose -f docker/docker-compose.yml up -d db redis

# Stop services
docker-compose -f docker/docker-compose.yml down

# Run migrations
alembic upgrade head

# Create user
python scripts/create_user.py user@example.com

# Verify setup
python scripts/verify_setup.py
```

## Common Issues

**Port 8000 in use?**
```bash
uvicorn src.api.main:app --port 8001
```

**Database connection failed?**
```bash
docker-compose -f docker/docker-compose.yml ps db
```

**PowerShell execution policy error?**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

**For detailed setup, see [INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md)**
