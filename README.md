# GenOrchestrator

<div align="center">

**An open-source, self-hostable multi-vendor GenAI orchestration platform**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)

*Unified API • Automatic Failover • Cost Optimization • Enterprise Ready*

[Documentation](#documentation) • [Quick Start](#quick-start) • [Use Cases](#use-cases) • [Contributing](#contributing)

</div>

---

## 🎯 What is GenOrchestrator?

GenOrchestrator is a orchestration layer designed for production use that sits between your applications and multiple GenAI providers (OpenAI, Anthropic, Google). It provides a unified API interface, automatic failover, cost optimization, and enterprise features while giving you full control over your infrastructure.

The platform is designed around extensible provider adapters, policy-driven routing, and operational transparency suitable for enterprise environments.

### Why Use GenOrchestrator?

- 🔄 **Avoid Vendor Lock-in**: Switch between providers without changing your code
- 💰 **Reduce Costs**: Automatically route to the most cost-effective provider
- 🛡️ **Increase Reliability**: Automatic failover ensures your app never goes down
- 📊 **Gain Insights**: Track usage, costs, and performance across all providers
- 🔒 **Enterprise Ready**: Budget controls, audit logs, and compliance features
- 🚀 **Self-Hosted**: Full control over your data and infrastructure

## ✨ Features

- **🔄 Unified API**: Single API interface compatible with OpenAI's format for multiple GenAI providers
- **🛡️ Automatic Failover**: Seamless failover between providers on errors or rate limits
- **💰 Cost Optimization**: Intelligent routing based on cost, quality, and budget constraints
- **🧪 A/B Testing**: Built-in framework for comparing models and providers
- **📊 Analytics**: Track usage, costs, latency, and performance metrics
- **🔐 Enterprise Features**: Budget management, audit logging, API key management
- **🚀 Self-Hostable**: Deploy on your own infrastructure with Docker or bare metal
- **⚡ High Performance**: Async/await architecture for maximum throughput

## Quick Start

### Option 1: Docker Compose (Recommended)

**Prerequisites**: Python 3.11+ and Docker installed ✅

```bash
# Clone the repository
git clone https://github.com/sree4all/genorchestrator.git
cd genorchestrator

# Copy environment file
cp env.example .env
# Edit .env with your API keys and configuration

# Start infrastructure (PostgreSQL + Redis)
cd docker
docker-compose up -d db redis
cd ..

# Set up Python environment
python -m venv venv
# Windows PowerShell:
venv\Scripts\Activate.ps1
# Windows Command Prompt:
venv\Scripts\activate.bat
# Linux/Mac:
source venv/bin/activate

# Install dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Create user and setup providers
python scripts/create_user.py admin@example.com --admin
python scripts/setup_providers.py

# Start application
uvicorn src.api.main:app --reload
```

### Option 2: Verify Setup

After setup, verify everything is working:

```bash
python scripts/verify_setup.py
```

📖 **Installation**: See [INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md) for complete setup guide  
📖 **Detailed Setup**: See [INFRASTRUCTURE_SETUP.md](INFRASTRUCTURE_SETUP.md) for comprehensive guide

## System Requirements

Before starting, check if your machine meets the requirements:

📋 **See [SYSTEM_REQUIREMENTS.md](SYSTEM_REQUIREMENTS.md) for detailed hardware and software requirements**

**Quick Summary:**
- **Minimum**: 2 CPU cores, 4 GB RAM, 10 GB storage, Python 3.11+
- **Recommended**: 4 CPU cores, 8 GB RAM, 20 GB storage, Python 3.11+
- **OS**: Windows 10+, macOS 11+, or Linux (Ubuntu 20.04+)

## 🎯 Use Cases

### 1. Multi-Provider Application

**Problem**: Your application needs to support multiple AI providers but don't want vendor lock-in.

**Solution**: Use GenOrchestrator as a unified interface.

```python
# Your code stays the same regardless of provider
import requests

response = requests.post(
    "http://your-genorchestrator/v1/chat/completions",
    headers={"Authorization": "Bearer your-api-key"},
    json={
        "messages": [{"role": "user", "content": "Hello!"}],
        "model": "gpt-3.5-turbo"
    }
)
# GenOrchestrator automatically routes to the best provider
```

### 2. Cost Optimization

**Problem**: Different providers have different pricing. You want to minimize costs.

**Solution**: Enable cost-optimized routing.

```bash
# Request with cost optimization
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "Explain quantum computing"}],
    "model": "gpt-3.5-turbo",
    "provider_preference": "cost_optimized"
  }'
```

### 3. High Availability

**Problem**: Single provider outages can bring down your application.

**Solution**: Automatic failover ensures continuous service.

```python
# If OpenAI is down, automatically fails over to Anthropic or Google
# No code changes needed - it just works!
```

### 4. A/B Testing Models

**Problem**: You want to compare different models to find the best one.

**Solution**: Use built-in A/B testing framework.

```python
# Set up A/B test comparing GPT-4 vs Claude
# GenOrchestrator tracks performance metrics automatically
```

### 5. Budget Management

**Problem**: You need to control spending across multiple providers.

**Solution**: Set budget limits per user or team.

```python
# Create user with budget limit
python scripts/create_user.py user@example.com --budget-limit 1000.0

# Requests automatically stop when budget is exceeded
```

### 6. Enterprise Compliance

**Problem**: You need audit logs and compliance tracking.

**Solution**: All requests are logged with full details.

- Request/response logging
- Cost tracking
- Performance metrics
- Error tracking

See [Use Cases Documentation](docs/use_cases.md) for more detailed examples.

## 📚 Documentation

### Getting Started
- [Quick Start Guide](QUICK_START.md) - Get up and running in 5 minutes
- [Installation Guide](INSTALLATION_GUIDE.md) - Complete step-by-step setup
- [System Requirements](SYSTEM_REQUIREMENTS.md) - Hardware and software requirements
- [Infrastructure Setup](INFRASTRUCTURE_SETUP.md) - Complete setup guide

### Configuration
- [Environment Configuration](ENV_CONFIGURATION.md) - Setting up your `.env` file
- [API Testing (PowerShell)](POWERSHELL_API_TESTING.md) - PowerShell examples

### API & Architecture
- [API Documentation](docs/api.md) - Complete API reference
- [Architecture](docs/architecture.md) - System design and architecture
- [Deployment Guide](docs/deployment.md) - Production deployment

### Use Cases & Examples
- [Use Cases](docs/use_cases.md) - Detailed use cases with code examples

## 🤝 Contributing

We welcome contributions! Please see our contributing guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Setup

```bash
# Clone repository
git clone https://github.com/sree4all/genorchestrator.git
cd genorchestrator

# Install development dependencies
pip install -r requirements.txt
pip install -e ".[dev]"

# Run tests
pytest

# Run linters
black src tests
ruff check src tests
mypy src
```

## 📊 Roadmap

- [ ] Streaming support for all providers
- [ ] Advanced analytics dashboard
- [ ] GraphQL API
- [ ] Kubernetes Helm charts
- [ ] More provider adapters (Cohere, Mistral, etc.)
- [ ] Webhook support for events
- [ ] Rate limiting per endpoint
- [ ] Caching layer improvements
- [ ] Database abstraction layer (support for MySQL, SQL Server, etc.)
- [ ] Alternative caching backends (Memcached, in-memory, etc.)

## 🐛 Reporting Issues

Found a bug? Have a feature request? Please open an issue on [GitHub Issues](https://github.com/sree4all/genorchestrator/issues).

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- Uses [SQLAlchemy](https://www.sqlalchemy.org/) for database operations
- Inspired by the need for vendor-agnostic AI orchestration

## ⚠️ AI-Assisted Development Disclosure

This project was developed using AI-assisted tools (including Cursor) as a productivity aid during implementation.

All system architecture, provider abstractions, routing logic, validation mechanisms, and final code review were designed, verified, and owned by the project maintainer. 

As with any open-source software, users are encouraged to:
- Review the code before deploying to production
- Perform thorough testing in their own environments
- Report issues and contribute improvements

This software is provided “as is,” without warranty of any kind.

## ⭐ Star History

If you find GenOrchestrator useful, please consider giving it a star on GitHub!

---

<div align="center">

**Made with ❤️ by [Sree](https://github.com/sree4all)**

[GitHub](https://github.com/sree4all/genorchestrator) • [Issues](https://github.com/sree4all/genorchestrator/issues) • [Discussions](https://github.com/sree4all/genorchestrator/discussions)

</div>
