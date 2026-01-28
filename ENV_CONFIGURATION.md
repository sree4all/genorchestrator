# Environment Configuration Guide

Complete guide for configuring your `.env` file.

## Quick Setup

```bash
# Copy template
cp env.example .env

# Edit with your preferred editor
code .env  # VS Code
# or
notepad .env  # Notepad
# or
nano .env  # Terminal editor
```

## Required Configuration

### Minimum Required Settings

```bash
# Database (matches Docker Compose defaults)
DATABASE_URL=postgresql+asyncpg://genorchestrator:password@localhost:5432/genorchestrator

# Redis (matches Docker Compose defaults)
REDIS_URL=redis://localhost:6379/0

# At least ONE provider API key (required)
OPENAI_API_KEY=sk-your-actual-key-here
# OR
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
# OR
GOOGLE_API_KEY=your-actual-key-here

# Security keys (REQUIRED - change these!)
JWT_SECRET=your-strong-random-secret-minimum-32-chars
API_KEY_ENCRYPTION_KEY=your-exactly-32-character-key!!
```

## Detailed Configuration

### Database Configuration

**Format:** `postgresql+asyncpg://username:password@host:port/database`

**Default (Docker Compose):**
```bash
DATABASE_URL=postgresql+asyncpg://genorchestrator:password@localhost:5432/genorchestrator
```

**Custom Database:**
- Change `genorchestrator` (username)
- Change `password` (password)
- Change `localhost:5432` (host:port)
- Change `genorchestrator` (database name)

### Redis Configuration

**Format:** `redis://host:port/db_number`

**Default (Docker Compose):**
```bash
REDIS_URL=redis://localhost:6379/0
```

**Custom Redis:**
- Change `localhost:6379` (host:port)
- Change `0` (database number)

### Provider API Keys

You need **at least one** provider API key.

#### OpenAI API Key

**Get it from:** [platform.openai.com](https://platform.openai.com) → API Keys → Create new secret key

**Format:** Starts with `sk-` or `sk-proj-`

**In .env:**
```bash
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

#### Anthropic API Key

**Get it from:** [console.anthropic.com](https://console.anthropic.com) → API Keys → Create Key

**Format:** Starts with `sk-ant-`

**In .env:**
```bash
ANTHROPIC_API_KEY=sk-ant-api03-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

#### Google API Key

**Get it from:** [Google Cloud Console](https://console.cloud.google.com) → Enable Generative AI API → Credentials → Create API Key

**Format:** Starts with `AIzaSy`

**In .env:**
```bash
GOOGLE_API_KEY=AIzaSyxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### Security Keys

#### JWT_SECRET

**Purpose:** JWT token generation

**Requirements:**
- Minimum 32 characters
- Strong random string
- Keep secret!

**Generate:**
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

**In .env:**
```bash
JWT_SECRET=your-generated-strong-random-secret-minimum-32-chars
```

#### API_KEY_ENCRYPTION_KEY

**Purpose:** Encrypts provider API keys stored in database

**Requirements:**
- Exactly 32 characters (recommended)
- Strong random string
- Keep secret!

**Generate:**
```bash
python -c "import secrets; print(secrets.token_urlsafe(24)[:32])"
```

**In .env:**
```bash
API_KEY_ENCRYPTION_KEY=your-32-character-encryption-key!!
```

**⚠️ Important:** If you change this after storing encrypted keys, you won't be able to decrypt them!

## Optional Configuration

### Application Settings

```bash
APP_NAME=GenOrchestrator
APP_VERSION=0.1.0
DEBUG=false  # Set to true for development
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR
HOST=0.0.0.0
PORT=8000
```

### Rate Limiting

```bash
RATE_LIMIT_ENABLED=true
RATE_LIMIT_REQUESTS=100  # Requests per window
RATE_LIMIT_WINDOW=60  # Seconds
```

### Cache Configuration

```bash
CACHE_ENABLED=true
CACHE_TTL=3600  # Seconds (1 hour default)
```

### CORS Configuration

```bash
# Comma-separated list of allowed origins
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8080
```

### Monitoring (Optional)

```bash
SENTRY_DSN=  # Sentry DSN for error tracking
PROMETHEUS_ENABLED=true
```

## Complete Example

```bash
# Application Settings
APP_NAME=GenOrchestrator
APP_VERSION=0.1.0
DEBUG=false
LOG_LEVEL=INFO
HOST=0.0.0.0
PORT=8000

# Database
DATABASE_URL=postgresql+asyncpg://genorchestrator:password@localhost:5432/genorchestrator

# Redis
REDIS_URL=redis://localhost:6379/0

# Provider API Keys (at least one required)
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
# ANTHROPIC_API_KEY=sk-ant-api03-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
# GOOGLE_API_KEY=AIzaSyxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Security Keys (CHANGE THESE!)
JWT_SECRET=your-generated-strong-random-secret-minimum-32-characters-long-here
API_KEY_ENCRYPTION_KEY=your-32-character-encryption-key!!

# CORS
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8080

# Rate Limiting
RATE_LIMIT_ENABLED=true
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW=60

# Cache
CACHE_ENABLED=true
CACHE_TTL=3600

# Monitoring
SENTRY_DSN=
PROMETHEUS_ENABLED=true
```

## Verification

```bash
# Check if .env exists
Test-Path .env  # PowerShell
# or
test -f .env  # Linux/Mac

# Verify configuration
python scripts/verify_setup.py
```

## Security Best Practices

1. **Never commit `.env`** - It's in `.gitignore`, only commit `env.example`
2. **Use strong secrets** - Generate random strings, don't use defaults in production
3. **Keep secrets secure** - Don't share `.env`, don't log secrets
4. **Rotate secrets regularly** - Change `JWT_SECRET` periodically

## Troubleshooting

### Environment Variables Not Loading

- Make sure `.env` is in project root
- Check file name is exactly `.env` (not `env` or `.env.txt`)
- Restart application after changing `.env`

### API Keys Not Working

- Verify API keys are correct (no extra spaces)
- Check API key has proper permissions
- Verify billing is set up (for OpenAI/Anthropic)

### Database Connection Failed

- Verify Docker services are running: `docker-compose ps`
- Check `DATABASE_URL` matches Docker Compose settings
- Ensure database is accessible

---

**Related:** [INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md) | [QUICK_START.md](QUICK_START.md)
