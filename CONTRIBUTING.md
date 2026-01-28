# Contributing to GenOrchestrator

Thank you for your interest in contributing to GenOrchestrator! This document provides guidelines and instructions for contributing.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How Can I Contribute?](#how-can-i-contribute)
- [Development Setup](#development-setup)
- [Development Workflow](#development-workflow)
- [Coding Standards](#coding-standards)
- [Testing](#testing)
- [Documentation](#documentation)
- [Submitting Changes](#submitting-changes)

## Code of Conduct

### Our Pledge

We are committed to providing a welcoming and inclusive environment for all contributors, regardless of background, experience level, gender, gender identity, sexual orientation, disability, personal appearance, race, ethnicity, age, religion, or nationality.

### Our Standards

- Be respectful and inclusive
- Welcome newcomers and help them learn
- Focus on constructive feedback
- Respect different viewpoints and experiences

## How Can I Contribute?

### Reporting Bugs

Before creating a bug report, please check existing issues to see if the problem has already been reported.

**Good Bug Reports Include:**
- Clear title and description
- Steps to reproduce
- Expected vs actual behavior
- Environment details (OS, Python version, etc.)
- Error messages or logs
- Minimal reproduction code if possible

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion, include:

- Clear description of the enhancement
- Use case and motivation
- Proposed solution (if you have one)
- Alternatives considered

### Pull Requests

- Fork the repository
- Create a feature branch (`git checkout -b feature/amazing-feature`)
- Make your changes
- Add tests if applicable
- Update documentation
- Ensure all tests pass
- Submit a pull request

## Development Setup

### Prerequisites

- Python 3.11+
- PostgreSQL 15+ (or Docker)
- Redis 7+ (or Docker)
- Git

### Initial Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/genorchestrator.git
cd genorchestrator

# Add upstream remote
git remote add upstream https://github.com/sree4all/genorchestrator.git

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
pip install -e ".[dev]"

# Set up pre-commit hooks
pre-commit install

# Copy environment file
cp env.example .env
# Edit .env with your configuration

# Start infrastructure
cd docker
docker-compose up -d db redis
cd ..

# Run migrations
alembic upgrade head

# Create test user
python scripts/create_user.py test@example.com
```

## Development Workflow

1. **Sync with upstream:**
   ```bash
   git checkout main
   git pull upstream main
   git push origin main
   ```

2. **Create feature branch:**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make changes and commit:**
   ```bash
   git add .
   git commit -m "feat: add amazing feature"
   ```

4. **Push and create PR:**
   ```bash
   git push origin feature/your-feature-name
   ```

## Coding Standards

### Python Style Guide

We follow PEP 8 with some modifications:

- **Line length**: 100 characters
- **Type hints**: Required for all function signatures
- **Docstrings**: Google style docstrings

### Code Formatting

We use `black` for code formatting and `ruff` for linting:

```bash
# Format code
black src tests

# Lint code
ruff check src tests

# Type checking
mypy src
```

### Commit Messages

We follow [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `style:` Code style changes (formatting, etc.)
- `refactor:` Code refactoring
- `test:` Adding or updating tests
- `chore:` Maintenance tasks

**Examples:**
```
feat: add support for Cohere provider
fix: resolve rate limiting issue with OpenAI
docs: update API documentation
refactor: improve error handling in adapters
```

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/unit/test_orchestrator.py

# Run with verbose output
pytest -v
```

### Writing Tests

- Place tests in `tests/` directory
- Use descriptive test names
- Follow AAA pattern (Arrange, Act, Assert)
- Mock external dependencies
- Test both success and failure cases

**Example:**
```python
import pytest
from src.core.orchestrator import Orchestrator

@pytest.mark.asyncio
async def test_orchestrator_initializes_providers(db_session):
    """Test that orchestrator initializes providers correctly."""
    # Arrange
    orchestrator = Orchestrator(db_session)
    
    # Act
    await orchestrator.initialize()
    
    # Assert
    assert len(orchestrator.registry.list_providers()) > 0
```

## Documentation

### Code Documentation

- Add docstrings to all public functions and classes
- Include type hints
- Document parameters and return values
- Add examples for complex functions

### User Documentation

- Update relevant `.md` files in the repository
- Add examples for new features
- Update API documentation if endpoints change
- Keep README.md up to date

## Submitting Changes

### Pull Request Process

1. **Update your branch:**
   ```bash
   git checkout main
   git pull upstream main
   git checkout your-feature-branch
   git rebase main
   ```

2. **Ensure quality:**
   - All tests pass
   - Code is formatted and linted
   - Documentation is updated
   - Commit messages follow conventions

3. **Create Pull Request:**
   - Use clear title and description
   - Reference related issues
   - Add screenshots if UI changes
   - Request review from maintainers

### Review Process

- Maintainers will review your PR
- Address feedback promptly
- Keep PR focused and small if possible
- Be patient - reviews take time

## Project Structure

```
genorchestrator/
├── src/                    # Source code
│   ├── adapters/          # Provider adapters
│   ├── api/                # API routes and middleware
│   ├── core/               # Core orchestration logic
│   ├── db/                 # Database session management
│   ├── models/             # Database models
│   ├── services/           # Services (cache, etc.)
│   └── utils/              # Utility functions
├── tests/                  # Test files
├── docs/                   # Documentation
├── scripts/                # Utility scripts
├── docker/                 # Docker configuration
└── alembic/                # Database migrations
```

## Areas for Contribution

### High Priority

- [ ] Additional provider adapters (Cohere, Mistral, etc.)
- [ ] Streaming support improvements
- [ ] Advanced caching strategies
- [ ] Performance optimizations
- [ ] More comprehensive tests

### Medium Priority

- [ ] GraphQL API
- [ ] Webhook support
- [ ] Advanced analytics
- [ ] Kubernetes deployment guides
- [ ] Monitoring and observability

### Low Priority

- [ ] UI dashboard
- [ ] Mobile SDKs
- [ ] Additional language examples
- [ ] Video tutorials

## Getting Help

- **GitHub Issues**: For bug reports and feature requests
- **GitHub Discussions**: For questions and discussions
- **Documentation**: Check existing docs first

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to GenOrchestrator! 🎉
