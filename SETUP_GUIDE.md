# 🚀 Healthcare Provider Validation System - Complete Setup Guide

This guide will help you set up and run the complete Healthcare Provider Validation System with both backend and frontend components.

## 📋 Prerequisites

### System Requirements
- **Python 3.9+** (for backend)
- **Node.js 18+** (for frontend)
- **npm or yarn** (package manager)
- **Git** (version control)

### Optional (for production)
- **Redis** (for caching)
- **PostgreSQL** (for database)
- **Docker** (for containerization)

## 🏗️ Project Structure

```
healthcare-validation-system/
├── backend/                 # FastAPI backend server
│   ├── app.py             # Main FastAPI application
│   ├── requirements.txt   # Python dependencies
│   └── start_backend.py   # Backend startup script
├── frontend/              # React frontend application
│   ├── src/              # Source code
│   ├── package.json      # Node.js dependencies
│   └── vite.config.ts    # Vite configuration
├── src/                   # Original Python system
│   ├── agents/           # AI agents
│   ├── core/             # Core models
│   ├── dashboard/        # Streamlit dashboard
│   └── scoring/          # Scoring algorithms
├── test_connection.py     # Connection test script
└── README.md             # Main documentation
```

## 🚀 Quick Start

### 1. Clone and Setup
```bash
# Clone the repository (if not already done)
git clone <repository-url>
cd healthcare-validation-system

# Install Python dependencies
pip install -r requirements.txt
pip install -r backend/requirements.txt
```

### 2. Start Backend Server
```bash
# Option 1: Using the startup script
python backend/start_backend.py

# Option 2: Using uvicorn directly
cd backend
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

### 3. Start Frontend Server
```bash
# Install dependencies
cd frontend
npm install

# Start development server
npm run dev
```

### 4. Test Connections
```bash
# Run connection test
python test_connection.py
```

## 🔧 Detailed Setup

### Backend Setup

#### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

#### 2. Configure Environment
Create a `.env` file in the backend directory:
```env
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000

# Database Configuration (optional)
DATABASE_URL=sqlite:///./healthcare_validation.db

# Redis Configuration (optional)
REDIS_URL=redis://localhost:6379

# API Keys (optional)
OPENAI_API_KEY=your_openai_key
GOOGLE_MAPS_API_KEY=your_google_maps_key
TWILIO_API_KEY=your_twilio_key
```

#### 3. Start Backend
```bash
# Development mode
python start_backend.py

# Production mode
uvicorn app:app --host 0.0.0.0 --port 8000 --workers 4
```

### Frontend Setup

#### 1. Install Dependencies
```bash
cd frontend
npm install
```

#### 2. Configure Environment
Create a `.env` file in the frontend directory:
```env
VITE_API_URL=http://localhost:8000/api
VITE_WS_URL=http://localhost:8000
```

#### 3. Start Frontend
```bash
# Development mode
npm run dev

# Production build
npm run build
npm run preview
```

## 🧪 Testing the System

### 1. Connection Test
```bash
python test_connection.py
```

Expected output:
```
✅ Backend is running and healthy
✅ API Endpoints: Working
✅ Frontend: Accessible
🎉 All connections successful!
```

### 2. Manual Testing

#### Backend API Test
```bash
# Test health endpoint
curl http://localhost:8000/health

# Test metrics endpoint
curl http://localhost:8000/api/metrics

# Test providers endpoint
curl http://localhost:8000/api/providers
```

#### Frontend Test
1. Open http://localhost:3000
2. Check if dashboard loads
3. Test file upload functionality
4. Test real-time console
5. Test results page

## 🔧 Troubleshooting

### Common Issues

#### 1. Backend Won't Start
**Error**: `ModuleNotFoundError: No module named 'fastapi'`
**Solution**:
```bash
pip install -r backend/requirements.txt
```

**Error**: `Port 8000 already in use`
**Solution**:
```bash
# Kill process using port 8000
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

#### 2. Frontend Won't Start
**Error**: `Module not found: Can't resolve 'react'`
**Solution**:
```bash
cd frontend
npm install
```

**Error**: `Port 3000 already in use`
**Solution**:
```bash
# Kill process using port 3000
netstat -ano | findstr :3000
taskkill /PID <PID> /F
```

#### 3. CORS Errors
**Error**: `Access to fetch at 'http://localhost:8000' from origin 'http://localhost:3000' has been blocked by CORS policy`
**Solution**: The backend is already configured with CORS. Check if backend is running.

#### 4. WebSocket Connection Failed
**Error**: `WebSocket connection failed`
**Solution**: 
1. Check if backend is running on port 8000
2. Verify WebSocket URL in frontend `.env` file
3. Check firewall settings

### Debug Mode

#### Backend Debug
```bash
# Enable debug logging
export PYTHONPATH=.
python -c "
import logging
logging.basicConfig(level=logging.DEBUG)
from backend.app import app
import uvicorn
uvicorn.run(app, host='0.0.0.0', port=8000, log_level='debug')
"
```

#### Frontend Debug
```bash
cd frontend
npm run dev -- --debug
```

## 🚀 Production Deployment

### Backend Deployment

#### Using Docker
```bash
# Build Docker image
docker build -t healthcare-backend -f backend/Dockerfile .

# Run container
docker run -p 8000:8000 healthcare-backend
```

#### Using PM2 (Node.js process manager)
```bash
# Install PM2
npm install -g pm2

# Start backend with PM2
pm2 start backend/start_backend.py --name healthcare-backend
```

### Frontend Deployment

#### Using Vercel
```bash
# Install Vercel CLI
npm install -g vercel

# Deploy to Vercel
cd frontend
vercel --prod
```

#### Using Netlify
```bash
# Build frontend
cd frontend
npm run build

# Deploy to Netlify
npx netlify deploy --prod --dir=dist
```

## 📊 Monitoring and Logs

### Backend Logs
```bash
# View backend logs
tail -f logs/backend.log

# View specific agent logs
tail -f logs/master_orchestrator.log
```

### Frontend Logs
```bash
# View browser console
# Open Developer Tools (F12) in browser
```

### System Health Check
```bash
# Check system status
curl http://localhost:8000/api/system/status

# Check metrics
curl http://localhost:8000/api/metrics
```

## 🔒 Security Configuration

### API Security
1. **Rate Limiting**: Configured in backend
2. **CORS**: Configured for localhost development
3. **Input Validation**: Pydantic models for validation
4. **Error Handling**: Proper error responses

### Frontend Security
1. **Environment Variables**: Never expose API keys
2. **Input Sanitization**: All inputs validated
3. **HTTPS**: Use HTTPS in production
4. **Content Security Policy**: Configure CSP headers

## 📈 Performance Optimization

### Backend Optimization
1. **Async Operations**: All I/O operations are async
2. **Connection Pooling**: Database connection pooling
3. **Caching**: Redis for caching (optional)
4. **Load Balancing**: Multiple worker processes

### Frontend Optimization
1. **Code Splitting**: Automatic code splitting
2. **Lazy Loading**: Components loaded on demand
3. **Bundle Optimization**: Tree shaking and minification
4. **CDN**: Static assets served from CDN

## 🧪 Testing

### Unit Tests
```bash
# Backend tests
cd backend
python -m pytest tests/

# Frontend tests
cd frontend
npm run test
```

### Integration Tests
```bash
# Run integration tests
python test_integration.py
```

### Load Tests
```bash
# Install locust
pip install locust

# Run load tests
locust -f tests/load_test.py --host=http://localhost:8000
```

## 📚 API Documentation

### Interactive API Docs
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### API Endpoints
- `GET /health` - Health check
- `GET /api/metrics` - System metrics
- `POST /api/validation/start` - Start validation
- `GET /api/providers` - Get providers
- `POST /api/upload` - Upload files

## 🤝 Development Workflow

### 1. Development Setup
```bash
# Start backend in one terminal
python backend/start_backend.py

# Start frontend in another terminal
cd frontend && npm run dev
```

### 2. Code Changes
- Backend changes: Auto-reload with uvicorn
- Frontend changes: Hot reload with Vite
- Both servers support hot reload

### 3. Testing Changes
```bash
# Test backend changes
python test_connection.py

# Test frontend changes
# Open browser and test functionality
```

## 📞 Support

### Getting Help
1. **Check logs** for error messages
2. **Run connection test** to verify setup
3. **Check documentation** for API details
4. **Create issue** on GitHub for bugs

### Common Commands
```bash
# Check if ports are in use
netstat -ano | findstr :8000
netstat -ano | findstr :3000

# Kill processes on ports
taskkill /PID <PID> /F

# Check Python packages
pip list | grep fastapi

# Check Node packages
npm list
```

---

## 🎉 Success!

If everything is working correctly, you should see:

1. **Backend**: Running on http://localhost:8000
2. **Frontend**: Running on http://localhost:3000
3. **API Docs**: Available at http://localhost:8000/docs
4. **Connection Test**: All tests passing

The system is now ready for healthcare provider data validation!

**Next Steps**:
1. Upload provider data via the frontend
2. Start validation runs
3. Monitor progress in real-time
4. Analyze results and generate reports