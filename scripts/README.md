# Setup Scripts

This directory contains utility scripts for setting up and managing GenOrchestrator.

## Prerequisites

1. Ensure your `.env` file is configured with database and Redis URLs
2. Run database migrations: `alembic upgrade head`
3. Make sure you have the required Python dependencies installed

## Available Scripts

### `create_user.py`

Creates a new user with an API key.

**Usage:**
```bash
# Create a basic user
python scripts/create_user.py user@example.com

# Create an admin user
python scripts/create_user.py admin@example.com --admin

# Create a user with custom settings
python scripts/create_user.py user@example.com \
  --name "John Doe" \
  --budget-limit 1000.0 \
  --rate-limit-requests 200 \
  --rate-limit-window 60
```

**Options:**
- `email` (required): User email address
- `--name`: User name (defaults to email prefix)
- `--admin`: Make user an admin
- `--budget-limit`: Budget limit in dollars (0 = unlimited)
- `--rate-limit-requests`: Rate limit requests per window
- `--rate-limit-window`: Rate limit window in seconds

**Output:**
The script will display the generated API key. **Save this key immediately** - it won't be shown again!

### `setup_providers.py`

Sets up providers with encrypted API keys in the database.

**Usage:**
```bash
# Set up all providers from environment variables
python scripts/setup_providers.py

# Set up a specific provider
python scripts/setup_providers.py --provider openai

# Set up a provider with a custom API key
python scripts/setup_providers.py --provider openai --api-key sk-...

# Set up a provider with custom settings
python scripts/setup_providers.py --provider openai \
  --name "openai-production" \
  --priority 10 \
  --disabled
```

**Options:**
- `--provider`: Set up a specific provider (openai, anthropic, google)
- `--api-key`: API key for the provider (overrides env var)
- `--name`: Custom provider name
- `--disabled`: Create provider as disabled
- `--priority`: Provider priority (higher = more preferred)

**Note:** If no `--api-key` is provided, the script will use the corresponding environment variable (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, or `GOOGLE_API_KEY`).

## Quick Start

1. **Set up environment:**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

2. **Run migrations:**
   ```bash
   alembic upgrade head
   ```

3. **Create your first user:**
   ```bash
   python scripts/create_user.py admin@example.com --admin
   ```

4. **Set up providers:**
   ```bash
   python scripts/setup_providers.py
   ```

5. **Start the application:**
   ```bash
   uvicorn src.api.main:app --reload
   ```

## Example Workflow

```bash
# 1. Create an admin user
python scripts/create_user.py admin@example.com --admin
# Save the API key that's displayed

# 2. Set up all providers
python scripts/create_providers.py

# 3. Test the API
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Authorization: Bearer YOUR_API_KEY_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "Hello!"}],
    "model": "gpt-3.5-turbo"
  }'
```
