# System Requirements

Hardware and software requirements for running GenOrchestrator.

## Quick Reference

| Component | Minimum | Recommended | Optimal |
|-----------|---------|-------------|---------|
| **CPU** | 2 cores | 4 cores | 8+ cores |
| **RAM** | 4 GB | 8 GB | 16 GB |
| **Storage** | 10 GB | 20 GB | 50 GB |
| **Network** | 1 Mbps | 10 Mbps | 50 Mbps |

## Hardware Requirements

### Minimum (Basic Testing)
- **CPU**: 2 cores
- **RAM**: 4 GB
- **Storage**: 10 GB free
- **Network**: 1 Mbps download

**Use Case**: Light testing, single user, low request volume

### Recommended (Development)
- **CPU**: 4 cores
- **RAM**: 8 GB
- **Storage**: 20 GB free (SSD)
- **Network**: 10+ Mbps download

**Use Case**: Active development, multiple users, moderate request volume

### Optimal (Production-like)
- **CPU**: 8+ cores
- **RAM**: 16 GB
- **Storage**: 50+ GB free (NVMe SSD)
- **Network**: 50+ Mbps download

**Use Case**: Load testing, performance benchmarking, production simulation

## Software Requirements

### Operating System

**Windows:**
- Windows 10 (1903+) or Windows 11 (64-bit)
- PowerShell 5.1+ or PowerShell Core 7+
- WSL2 recommended for Docker

**macOS:**
- macOS Big Sur (11.0) or later
- Supports Intel and Apple Silicon

**Linux:**
- Ubuntu 20.04+ (22.04 recommended)
- Debian 11+, Fedora 36+, CentOS Stream 9+
- x86_64 or ARM64

### Required Software

**Python:**
- Python 3.11+ (3.12 recommended)
- pip (included with Python)

**Database:**
- PostgreSQL 15+ (or Docker)
- Redis 7+ (or Docker)

**Optional but Recommended:**
- Docker Desktop 4.20+ (simplifies setup)
- Git 2.30+
- Code editor (VS Code, PyCharm, etc.)

## Network Requirements

### Ports

**Required:**
- **8000** - API server (default, configurable)
- **5432** - PostgreSQL (if local)
- **6379** - Redis (if local)

**Outbound:**
- **HTTPS (443)** - To OpenAI, Anthropic, Google APIs

### Internet Connection

- **Minimum**: 1 Mbps download, 0.5 Mbps upload
- **Recommended**: 10+ Mbps download, 2+ Mbps upload
- **Latency**: < 100ms to API providers

## Storage Breakdown

- **Application**: ~4 MB
- **Dependencies**: ~2 GB
- **Database**: ~1-20 GB (grows with usage)
- **Docker images**: ~1-2 GB (if using)
- **Logs**: ~100 MB - 1 GB
- **Total**: ~10-50 GB

## Resource Usage Estimates

### Idle State
- **CPU**: < 1% per core
- **RAM**: ~1.5 GB total
- **Network**: Minimal

### Light Load (1-10 req/min)
- **CPU**: 5-15% per core
- **RAM**: ~2 GB total
- **Network**: ~100 KB/s

### Moderate Load (10-100 req/min)
- **CPU**: 20-40% per core
- **RAM**: ~4 GB total
- **Network**: ~500 KB/s

### Heavy Load (100+ req/min)
- **CPU**: 50-80% per core
- **RAM**: ~8 GB total
- **Network**: ~2 MB/s

## Verification Commands

```bash
# Check Python
python --version  # Need 3.11+

# Check RAM (Linux/Mac)
free -h  # Linux
vm_stat | grep "Pages free"  # macOS

# Check disk space
df -h  # Linux/Mac
wmic logicaldisk get size,freespace,caption  # Windows

# Check CPU cores
nproc  # Linux
sysctl -n hw.ncpu  # macOS
echo %NUMBER_OF_PROCESSORS%  # Windows

# Check Docker
docker --version
docker-compose --version
```

## Pre-Flight Checklist

- [ ] Python 3.11+ installed
- [ ] 4+ GB RAM available
- [ ] 10+ GB storage free
- [ ] Stable internet connection
- [ ] Docker installed (optional but recommended)
- [ ] At least one provider API key

## Platform-Specific Notes

### Windows
- Docker requires WSL2
- Enable virtualization in BIOS
- Use PowerShell 5.1+ or PowerShell Core 7+

### macOS
- Apple Silicon fully supported
- Use Homebrew for easy installation
- Docker Desktop works on both Intel and Apple Silicon

### Linux
- Most distributions supported
- Use system package manager
- Ensure PostgreSQL and Redis services are enabled

---

**For detailed installation, see [INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md)**
