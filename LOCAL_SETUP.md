# 🚀 Nexus Protocol - Local Setup Guide (No Docker Required)

This guide will help you set up and run the Nexus Consciousness Protocol without Docker, perfect for systems where Docker is not available.

## 📋 Prerequisites

### Required Software
- **Python 3.9+** - Download from [python.org](https://python.org)
- **Node.js 18+** - Download from [nodejs.org](https://nodejs.org)
- **Git** - For cloning the repository

### Optional (for enhanced features)
- **PostgreSQL** - For production database (uses SQLite by default)
- **Redis** - For caching (uses in-memory storage by default)

## 🛠️ Quick Start (5 minutes)

### 1. Clone and Navigate
```bash
git clone https://github.com/your-org/nexus-consciousness-protocol
cd nexus-consciousness-protocol
```

### 2. One-Command Setup
```bash
# Simply run the local launcher
start-local.bat
```

## 🔧 Manual Setup (if needed)

### Backend Setup
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # On Windows
pip install -r requirements.txt
python api/main.py
```

### Frontend Setup
```bash
npm install
npm run dev
```

## 🌐 Access Points
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## ⚙️ Configuration

### Database Options
By default, the local setup uses:
- **SQLite** for development (zero configuration)
- **In-memory storage** for Redis-like functionality

### To use PostgreSQL:
1. Install PostgreSQL
2. Create database: `nexus_local`
3. Update `backend/src/config/setting.py`:
```python
DATABASE_URL = "postgresql://user:password@localhost:5432/nexus_local"
```

### To use Redis:
1. Install Redis
2. Update `backend/src/config/setting.py`:
```python
REDIS_URL = "redis://localhost:6379"
```

## 🐛 Troubleshooting

### Common Issues

**Python not found**
- Ensure Python is added to PATH
- Try: `python --version`

**Node.js not found**
- Ensure Node.js is added to PATH
- Try: `node --version`

**Port already in use**
- Backend: Change port in `backend/api/main.py`
- Frontend: Change port in `vite.config.ts`

**Module not found errors**
- Backend: `pip install -r requirements.txt`
- Frontend: `npm install`

## 📊 Performance Notes

- **Local mode** uses SQLite by default (sufficient for development)
- **Memory usage** is significantly lower than Docker containers
- **Startup time** is faster without container overhead

## 🔄 Switching Back to Docker

If you later install Docker, you can use:
```bash
start-nexus.bat -docker
```

## 📞 Support

For issues with local setup:
1. Check this guide first
2. Verify all prerequisites are installed
3. Check the troubleshooting section
4. Open an issue with your system details

---
*This setup eliminates Docker dependencies while maintaining full functionality for development and testing.*
