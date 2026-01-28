# Infrastructure Setup Guide

This guide will walk you through setting up all the infrastructure components needed to run GenOrchestrator.

## 📋 Prerequisites

Before starting, ensure you have:

- ✅ **Python 3.11+** installed (✅ Verified: Python 3.14.2)
- ✅ **Docker & Docker Compose** installed (✅ Verified: Docker 29.1.3)
- **API Keys** for at least one provider (OpenAI, Anthropic, or Google)

**Note**: PostgreSQL and Redis will be run via Docker, so no separate installation needed.

---

## 🐳 Option 1: Docker Compose Setup (Recommended)

This is the easiest way to get everything running quickly.

### Step 1: Verify Installation (Quick Check)

```bash
# Verify Python (should show 3.11+)
python --version

# Verify Docker
docker --version

# Verify Docker Compose
docker-compose --version
```

✅ **Your system is ready!** Python and Docker are installed.

### Step 2: Navigate to Project Directory

```bash
cd genorchestrator
```

### Step 3: Create Environment File

```bash
# Copy the example environment file
cp env.example .env
```

### Step 4: Configure Environment Variables

Edit `.env` file with your settings:

```bash
# Required: Database (matches docker-compose defaults)
DATABASE_URL=postgresql+asyncpg://genorchestrator:password@localhost:5432/genorchestrator

# Required: Redis (matches docker-compose defaults)
REDIS_URL=redis://localhost:6379/0

# Required: At least one provider API key
OPENAI_API_KEY=sk-your-actual-key-here
# ANTHROPIC_API_KEY=sk-ant-your-key-here
# GOOGLE_API_KEY=your-key-here

# Required: Security keys (CHANGE THESE!)
JWT_SECRET=your-strong-random-secret-here-minimum-32-chars
API_KEY_ENCRYPTION_KEY=your-32-character-encryption-key!!

# Optional: Adjust rate limits
RATE_LIMIT_ENABLED=true
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW=60
```

**Important Security Notes:**
- Generate a strong `JWT_SECRET` (at least 32 characters)
- Generate a 32-character `API_KEY_ENCRYPTION_KEY`
- Never commit `.env` to version control

### Step 5: Start Infrastructure Services

```bash
# Start PostgreSQL and Redis
cd docker
docker-compose up -d db redis

# Verify services are running
docker-compose ps
```

You should see:
```
NAME                STATUS          PORTS
docker-db-1         Up (healthy)   0.0.0.0:5432->5432/tcp
docker-redis-1      Up (healthy)   0.0.0.0:6379->6379/tcp
```

### Step 6: Verify Services are Healthy

```bash
# Test PostgreSQL connection
docker-compose exec db psql -U genorchestrator -d genorchestrator -c "SELECT version();"

# Test Redis connection
docker-compose exec redis redis-cli ping
# Should return: PONG
```

### Step 7: Set Up Python Environment

```bash
# Go back to project root
cd ..

# Create virtual environment (if not exists)
python -m venv venv

# Activate virtual environment
# Windows PowerShell:
venv\Scripts\Activate.ps1
# Windows Command Prompt:
venv\Scripts\activate.bat
# Linux/Mac:
source venv/bin/activate

# Upgrade pip to latest version
python -m pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt
```

**Note**: If you get an execution policy error on Windows PowerShell, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Step 8: Run Database Migrations

```bash
# Run migrations to create all tables
alembic upgrade head
```

Expected output:
```
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade  -> 001, Initial migration
```

### Step 9: Create Initial User

```bash
# Create an admin user
python scripts/create_user.py sree4all@gmail.com --admin
```

**IMPORTANT**: Save the API key that's displayed! You'll need it to make API requests.

Example output:
```
✅ User created successfully!
   Email: admin@example.com
   Name: admin
   User ID: 1
   Admin: True

🔑 API Key (save this - it won't be shown again):
   go_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### Step 10: Set Up Providers

```bash
# Set up all providers from environment variables
python scripts/setup_providers.py
```

Expected output:
```
🚀 Setting up providers...

✅ Created provider: openai (openai)
   Priority: 10
   Enabled: True
   Cost (input): $0.0015/1k tokens
   Cost (output): $0.002/1k tokens

✅ Setup complete! 1 provider(s) configured.
```

### Step 11: Start the Application

```bash
# Start the FastAPI server
uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### Step 12: Verify Everything Works

```bash
# Test health endpoint
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "database": "healthy",
  "redis": "healthy",
  "providers": {
    "openai": "healthy"
  }
}
```

### Step 13: Test API with Authentication

```bash
# Replace YOUR_API_KEY with the key from Step 9
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "Hello!"}],
    "model": "gpt-3.5-turbo"
  }'
```

---

## 💻 Option 2: Manual Setup (Local Development)

If you prefer to run services locally without Docker.

### Step 1: Install PostgreSQL

**Windows:**
- Download from [PostgreSQL Downloads](https://www.postgresql.org/download/windows/)
- Install and note the password you set for the `postgres` user

**Mac:**
```bash
brew install postgresql@15
brew services start postgresql@15
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install postgresql-15 postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

### Step 2: Create PostgreSQL Database

```bash
# Connect to PostgreSQL
psql -U postgres

# Create database and user
CREATE DATABASE genorchestrator;
CREATE USER genorchestrator WITH PASSWORD 'your_password_here';
GRANT ALL PRIVILEGES ON DATABASE genorchestrator TO genorchestrator;
\q
```

### Step 3: Install Redis

**Windows:**
- Download from [Redis for Windows](https://github.com/microsoftarchive/redis/releases)
- Or use WSL2 with Linux Redis

**Mac:**
```bash
brew install redis
brew services start redis
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install redis-server
sudo systemctl start redis-server
sudo systemctl enable redis-server
```

### Step 4: Verify Redis is Running

```bash
redis-cli ping
# Should return: PONG
```

### Step 5: Configure Environment

```bash
# Copy environment file
cp env.example .env
```

Edit `.env` with your local database credentials:

```bash
# Update with your local PostgreSQL credentials
DATABASE_URL=postgresql+asyncpg://genorchestrator:your_password@localhost:5432/genorchestrator

# Redis (default local)
REDIS_URL=redis://localhost:6379/0

# Add your API keys
OPENAI_API_KEY=sk-your-key-here
```

### Step 6: Set Up Python Environment

```bash
# Create virtual environment
python -m venv venv

# Activate
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 7: Run Migrations

```bash
alembic upgrade head
```

### Step 8: Create User and Providers

```bash
# Create user
python scripts/create_user.py admin@example.com --admin

# Set up providers
python scripts/setup_providers.py
```

### Step 9: Start Application

```bash
uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 🔍 Verification Checklist

After setup, verify all components:

- [ ] PostgreSQL is running and accessible
- [ ] Redis is running and accessible
- [ ] Database migrations completed successfully
- [ ] At least one user created with API key
- [ ] At least one provider configured
- [ ] Application starts without errors
- [ ] Health endpoint returns `{"status": "healthy"}`
- [ ] Can make authenticated API requests

---

## 🐛 Troubleshooting

### PostgreSQL Connection Issues

**Error**: `could not connect to server`

**Solutions:**
1. Verify PostgreSQL is running:
   ```bash
   # Docker
   docker-compose ps
   
   # Local
   sudo systemctl status postgresql
   ```

2. Check connection string in `.env`:
   ```bash
   DATABASE_URL=postgresql+asyncpg://user:password@host:port/database
   ```

3. Test connection manually:
   ```bash
   psql -U genorchestrator -d genorchestrator -h localhost
   ```

### Redis Connection Issues

**Error**: `Error connecting to Redis`

**Solutions:**
1. Verify Redis is running:
   ```bash
   # Docker
   docker-compose ps redis
   
   # Local
   redis-cli ping
   ```

2. Check Redis URL in `.env`:
   ```bash
   REDIS_URL=redis://localhost:6379/0
   ```

3. Test connection:
   ```bash
   redis-cli -h localhost -p 6379 ping
   ```

### Migration Issues

**Error**: `Target database is not up to date`

**Solutions:**
1. Check current migration status:
   ```bash
   alembic current
   ```

2. Show migration history:
   ```bash
   alembic history
   ```

3. Force upgrade:
   ```bash
   alembic upgrade head
   ```

### API Key Issues

**Error**: `Invalid API key`

**Solutions:**
1. Verify user exists:
   ```bash
   # Check database
   psql -U genorchestrator -d genorchestrator -c "SELECT email, is_active FROM users;"
   ```

2. Create a new user if needed:
   ```bash
   python scripts/create_user.py user@example.com
   ```

3. Use correct Authorization header format:
   ```bash
   Authorization: Bearer go_xxxxxxxxxxxxx
   # OR
   Authorization: ApiKey go_xxxxxxxxxxxxx
   ```

### Provider Issues

**Error**: `Provider not found` or `Provider unhealthy`

**Solutions:**
1. Check providers in database:
   ```bash
   psql -U genorchestrator -d genorchestrator -c "SELECT name, type, enabled, status FROM providers;"
   ```

2. Re-run provider setup:
   ```bash
   python scripts/setup_providers.py
   ```

3. Verify API keys in `.env` are correct

### Port Already in Use

**Error**: `Address already in use`

**Solutions:**
1. Find process using port 8000:
   ```bash
   # Windows
   netstat -ano | findstr :8000
   
   # Linux/Mac
   lsof -i :8000
   ```

2. Kill the process or use a different port:
   ```bash
   uvicorn src.api.main:app --port 8001
   ```

---

## 📊 Infrastructure Requirements

### Minimum Requirements (Development)

- **CPU**: 2 cores
- **RAM**: 4 GB
- **Storage**: 10 GB
- **Network**: Internet connection for API calls

### Recommended (Production)

- **CPU**: 4+ cores
- **RAM**: 8+ GB
- **Storage**: 50+ GB (SSD recommended)
- **Network**: Stable internet with low latency
- **PostgreSQL**: 2 GB RAM allocated
- **Redis**: 1 GB RAM allocated

### Service Ports

- **API**: 8000 (default)
- **PostgreSQL**: 5432 (default)
- **Redis**: 6379 (default)

---

## 🔐 Security Checklist

Before going to production:

- [ ] Changed `JWT_SECRET` to a strong random value
- [ ] Changed `API_KEY_ENCRYPTION_KEY` to a 32-character random value
- [ ] Updated database passwords
- [ ] Restricted database access (firewall rules)
- [ ] Enabled SSL/TLS for PostgreSQL
- [ ] Configured Redis password authentication
- [ ] Set up proper CORS origins
- [ ] Configured rate limits appropriately
- [ ] Set up monitoring and logging
- [ ] Backed up encryption keys securely

---

## 📚 Next Steps

Once infrastructure is set up:

1. **Read API Documentation**: `docs/api.md`
2. **Review Architecture**: `docs/architecture.md`
3. **Explore Use Cases**: `docs/use_cases.md`
4. **Set up Monitoring**: Configure Prometheus/Sentry
5. **Load Testing**: Test rate limiting and performance

---

## 🆘 Getting Help

If you encounter issues:

1. Check the troubleshooting section above
2. Review application logs
3. Verify all environment variables are set correctly
4. Check service health endpoints
5. Review the implementation summary: `IMPLEMENTATION_SUMMARY.md`

---

**Last Updated**: Infrastructure setup guide created
**Status**: Ready for deployment
