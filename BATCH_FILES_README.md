# 🚀 Alpha Evolve v2.0 - Quick Launch Guide

## Windows Batch Files for Easy Launch

---

## 📋 **Available Batch Files**

### 1. **`launch_alpha_evolve.bat`** ⭐ **MAIN LAUNCHER**
Interactive menu with all options:
- **Option 1:** Full API Mode
- **Option 2:** Demo Mode  
- **Option 3:** Stop All Services
- **Option 4:** Exit

**Usage:** Double-click `launch_alpha_evolve.bat`

---

### 2. **`demo_mode.bat`** 🎯 **QUICK DEMO**
Starts demo mode instantly:
- Streamlit dashboard only
- Mock data (no external APIs)
- Perfect for presentations
- No dependencies required

**Usage:** Double-click `demo_mode.bat`

---

### 3. **`full_api_mode.bat`** ⚡ **FULL SYSTEM**
Starts complete system:
- FastAPI backend (port 8000)
- Streamlit dashboard (port 8501)
- All validation services
- Requires Redis for full features

**Usage:** Double-click `full_api_mode.bat`

---

### 4. **`stop_services.bat`** 🛑 **STOP ALL**
Stops all running services:
- FastAPI backend
- Streamlit dashboard
- Any related Python processes

**Usage:** Double-click `stop_services.bat`

---

## 🎯 **Quick Start**

### **For Quick Demo:**
```bash
# Just double-click:
demo_mode.bat
```

### **For Full System:**
```bash
# Double-click:
full_api_mode.bat
```

### **For Menu:**
```bash
# Double-click:
launch_alpha_evolve.bat
```

---

## 📊 **Mode Comparison**

| Feature | Demo Mode | Full API Mode |
|---------|-----------|---------------|
| **Dashboard** | ✅ Yes | ✅ Yes |
| **FastAPI Backend** | ❌ No | ✅ Yes |
| **API Endpoints** | ❌ No | ✅ Yes |
| **Real Validation** | ❌ Mock Data | ✅ Real |
| **ChromaDB** | ❌ No | ✅ Yes |
| **Graph Service** | ✅ Yes | ✅ Yes |
| **Dependencies** | Minimal | Full |
| **Startup Time** | ~3 seconds | ~5 seconds |
| **Port** | 8501 | 8000 + 8501 |

---

## 🔧 **Requirements**

### **Demo Mode:**
- ✅ Python 3.9+
- ✅ Streamlit (`pip install streamlit`)
- ✅ Basic dependencies

### **Full API Mode:**
- ✅ Python 3.9+
- ✅ All dependencies (`pip install -r requirements_alpha_v2.txt`)
- ✅ Redis (optional but recommended)
- ✅ ChromaDB (auto-installed)

---

## 📝 **Usage Examples**

### **Scenario 1: Quick Presentation**
```bash
# Just run demo mode
demo_mode.bat
# Opens dashboard at http://localhost:8501
```

### **Scenario 2: Full Development**
```bash
# Run full API mode
full_api_mode.bat
# Backend: http://localhost:8000
# Dashboard: http://localhost:8501
# API Docs: http://localhost:8000/docs
```

### **Scenario 3: Testing**
```bash
# Use menu launcher
launch_alpha_evolve.bat
# Select option 1 for full mode
# Test features
# Select option 3 to stop
```

---

## 🐛 **Troubleshooting**

### **Port Already in Use**
```bash
# Stop all services first
stop_services.bat
# Then restart
```

### **Python Not Found**
- Make sure Python is installed
- Add Python to PATH
- Or use full path: `C:\Python311\python.exe`

### **Virtual Environment Issues**
- Batch files auto-detect `healthcare_env`
- If not found, uses system Python
- Create venv: `python -m venv healthcare_env`

### **Missing Dependencies**
```bash
# Install requirements
pip install -r requirements_alpha_v2.txt
```

---

## 📍 **Access URLs**

### **Demo Mode:**
- Dashboard: http://localhost:8501

### **Full API Mode:**
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs
- Dashboard: http://localhost:8501
- Health Check: http://localhost:8000/health

---

## 🎓 **Tips**

1. **For Presentations:** Use `demo_mode.bat` - fastest startup
2. **For Development:** Use `full_api_mode.bat` - all features
3. **For Testing:** Use `launch_alpha_evolve.bat` - easy switching
4. **To Stop:** Use `stop_services.bat` or close windows

---

## ✅ **Quick Test**

```bash
# 1. Start demo mode
demo_mode.bat

# 2. Open browser
# http://localhost:8501

# 3. Explore dashboard
# All features work with mock data!

# 4. Stop when done
# Press Ctrl+C or close window
```

---

**🎉 Enjoy Alpha Evolve v2.0!**

For more information, see `README_ALPHA_EVOLVE_V2.md`


