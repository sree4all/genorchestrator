# Installation Guide

Complete guide for installing and setting up GenOrchestrator on your system.

## Table of Contents

- [System Requirements](#system-requirements)
- [Prerequisites](#prerequisites)
- [Installation Steps](#installation-steps)
- [Configuration](#configuration)
- [Verification](#verification)
- [Troubleshooting](#troubleshooting)

---

## System Requirements

### Minimum Requirements
- **CPU**: 2 cores
- **RAM**: 4 GB
- **Storage**: 10 GB free
- **OS**: Windows 10+, macOS 11+, or Linux (Ubuntu 20.04+)
- **Python**: 3.11+ (3.12 recommended)
- **Docker**: Optional but recommended

### Recommended Requirements
- **CPU**: 4 cores
- **RAM**: 8 GB
- **Storage**: 20 GB free (SSD)
- **Python**: 3.12
- **Docker Desktop**: 4.20+

For detailed requirements, see [SYSTEM_REQUIREMENTS.md](SYSTEM_REQUIREMENTS.md).

---

## Prerequisites

### 1. Install Python

#### Windows

**Method 1: Official Installer (Recommended)**
1. Download from [python.org/downloads](https://www.python.org/downloads/)
2. Run installer
3. ✅ **Check "Add Python to PATH"**
4. Click "Install Now"

**Method 2: Microsoft Store**
1. Open Microsoft Store
2. Search "Python 3.12"
3. Click Install

**Verify Installation:**
```powershell
python --version  # Should show Python 3.11+
pip --version
```

**Troubleshooting:**
- If "Python is not recognized", add Python to PATH manually or reinstall with "Add to PATH" checked
- If multiple Python versions, use `py -3.12` launcher

#### macOS

```bash
# Using Homebrew (recommended)
brew install python@3.12

# Or download from python.org
```

**Verify:**
```bash
python3 --version
pip3 --version
```

#### Linux

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install python3.11 python3.11-venv python3.11-dev

# Fedora
sudo dnf install python3.11 python3.11-devel
```

**Verify:**
```bash
python3 --version
pip3 --version
```

### 2. Install Docker (Recommended)

Docker simplifies running PostgreSQL and Redis.

#### Windows
- Download [Docker Desktop for Windows](https://www.docker.com/products/docker-desktop)
- Requires WSL2 (included in installer)

#### macOS
- Download [Docker Desktop for Mac](https://www.docker.com/products/docker-desktop)
- Supports Intel and Apple Silicon

#### Linux
```bash
# Ubuntu/Debian
sudo apt-get install docker.io docker-compose

# Or use official installer
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
```

**Verify:**
```bash
docker --version
docker-compose --version
```

### 3. Get API Keys

You need at least one provider API key:

- **OpenAI**: [platform.openai.com](https://platform.openai.com) → API Keys
- **Anthropic**: [console.anthropic.com](https://console.anthropic.com) → API Keys
- **Google**: [Google Cloud Console](https://console.cloud.google.com) → Enable Generative AI API → Create API Key

---

## Installation Steps

### Step 1: Clone Repository

```bash
git clone https://github.com/sree4all/genorchestrator.git
cd genorchestrator
```

### Step 2: Start Infrastructure Services

**Using Docker (Recommended):**
```bash
cd docker
docker-compose up -d db redis
docker-compose ps  # Verify services are running
cd ..
```

**Expected Output:**
```
NAME                STATUS          PORTS
docker-db-1         Up (healthy)   0.0.0.0:5432->5432/tcp
docker-redis-1      Up (healthy)   0.0.0.0:6379->6379/tcp
```

**Manual Installation:**
- Install PostgreSQL 15+ and Redis 7+
- Start services manually
- Update `DATABASE_URL` and `REDIS_URL` in `.env`

### Step 3: Configure Environment

```bash
# Copy template
cp env.example .env

# Edit .env file
# Windows: notepad .env or code .env
# macOS/Linux: nano .env or code .env
```

**Minimum Required Settings:**
```bash
# Database (matches Docker defaults)
DATABASE_URL=postgresql+asyncpg://genorchestrator:password@localhost:5432/genorchestrator

# Redis (matches Docker defaults)
REDIS_URL=redis://localhost:6379/0

# At least one provider API key
OPENAI_API_KEY=sk-your-actual-key-here

# Security keys (CHANGE THESE!)
JWT_SECRET=your-strong-random-secret-minimum-32-chars
API_KEY_ENCRYPTION_KEY=your-32-character-key-here!!
```

**Generate Secure Keys:**
```bash
# Generate JWT_SECRET (32+ characters)
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Generate API_KEY_ENCRYPTION_KEY (exactly 32 characters)
python -c "import secrets; print(secrets.token_urlsafe(24)[:32])"
```

For detailed configuration, see [ENV_CONFIGURATION.md](ENV_CONFIGURATION.md).

### Step 4: Set Up Python Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows PowerShell:
venv\Scripts\Activate.ps1

# Windows Command Prompt:
venv\Scripts\activate.bat

# macOS/Linux:
source venv/bin/activate

# If PowerShell execution policy error:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

**Install Dependencies:**
```bash
# Upgrade pip
python -m pip install --upgrade pip

# Install requirements
pip install -r requirements.txt
```

### Step 5: Initialize Database

```bash
# Run migrations
alembic upgrade head

# Create admin user
python scripts/create_user.py admin@example.com --admin

# IMPORTANT: Save the API key displayed!
# Format: go_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Set up providers
python scripts/setup_providers.py
```

### Step 6: Start Application

```bash
# Make sure virtual environment is activated
uvicorn src.api.main:app --reload
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

---

## Verification

### Option 1: Use Verification Script

```bash
python scripts/verify_setup.py
```

### Option 2: Manual Testing

**Health Check:**
```bash
# PowerShell
Invoke-RestMethod -Uri http://localhost:8000/health

# curl
curl http://localhost:8000/health
```

**Test API:**
```powershell
# PowerShell
$headers = @{
    'Authorization' = 'Bearer YOUR_API_KEY'
    'Content-Type' = 'application/json'
}
$body = @{
    messages = @(
        @{ role = "user"; content = "Hello!" }
    )
    model = "gpt-3.5-turbo"
} | ConvertTo-Json -Depth 10
Invoke-RestMethod -Uri 'http://localhost:8000/v1/chat/completions' -Method Post -Headers $headers -Body $body

# Or use test script
.\scripts\test_api.ps1 -ApiKey "YOUR_API_KEY"
```

---

## Common Commands Reference

```bash
# Start services
cd docker && docker-compose up -d db redis && cd ..

# Stop services
cd docker && docker-compose down && cd ..

# Activate virtual environment
# Windows PowerShell:
venv\Scripts\Activate.ps1
# macOS/Linux:
source venv/bin/activate

# Run migrations
alembic upgrade head

# Create user
python scripts/create_user.py user@example.com

# Setup providers
python scripts/setup_providers.py

# Start server
uvicorn src.api.main:app --reload

# Verify setup
python scripts/verify_setup.py
```

---

## Troubleshooting

### PowerShell Execution Policy Error

**Error:** `cannot be loaded because running scripts is disabled`

**Solution:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Port Already in Use

**Error:** Port 8000 is busy

**Solution:**
```bash
uvicorn src.api.main:app --port 8001
```

### Docker Services Not Starting

**Check Status:**
```bash
cd docker
docker-compose ps
docker-compose logs db
docker-compose logs redis
```

**Restart Services:**
```bash
docker-compose restart db redis
```

### Database Connection Failed

**Verify PostgreSQL:**
```bash
cd docker
docker-compose ps db
docker-compose logs db
```

**Check .env:**
- Verify `DATABASE_URL` matches Docker Compose settings
- Ensure no extra spaces in connection string

### Python Not Found

**Windows:**
- Reinstall Python with "Add to PATH" checked
- Or use `py -3.12` launcher

**macOS/Linux:**
- Use `python3` instead of `python`
- Ensure Python is in PATH

### Environment Variables Not Loading

**Check:**
- `.env` file is in project root
- File name is exactly `.env` (not `env` or `.env.txt`)
- Restart application after changing `.env`

### API Keys Not Working

**Verify:**
- No extra spaces in API keys
- API key has proper permissions
- Billing is set up (for OpenAI/Anthropic)
- Check provider status: `python scripts/check_providers.py`

---

## Next Steps

- **API Documentation**: See [docs/api.md](docs/api.md)
- **Architecture**: See [docs/architecture.md](docs/architecture.md)
- **Use Cases**: See [docs/use_cases.md](docs/use_cases.md)
- **Environment Config**: See [ENV_CONFIGURATION.md](ENV_CONFIGURATION.md)

---

**Need Help?** Run `python scripts/verify_setup.py` to diagnose issues.
