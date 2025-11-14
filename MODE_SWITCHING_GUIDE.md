# 🔄 Mode Switching Guide - Healthcare Provider Validation System

## 🎯 **Quick Start**

### **Option 1: Easy Mode Switching (Windows)**
```bash
# Run in mock mode (no APIs)
switch_mode.bat mock

# Run in API mode (with APIs)
switch_mode.bat api

# Check current status
switch_mode.bat status
```

### **Option 2: Python Commands**
```bash
# Set to mock mode
python config.py mode mock

# Set to API mode
python config.py mode api

# Check status
python config.py status

# Run system
python run_system.py
```

---

## 🎭 **Mock Mode (Default)**

### **What It Does:**
- ✅ **No External APIs**: No calls to NPI Registry, Google Maps, Twilio, etc.
- ✅ **Simulated Responses**: Realistic mock data and responses
- ✅ **Realistic Delays**: Simulates API call timing
- ✅ **Perfect for Development**: No API keys required
- ✅ **Consistent Results**: Predictable behavior for testing

### **Features:**
- **Phone Validation**: 85% success rate simulation
- **Email Validation**: 90% success rate for common domains
- **NPI Validation**: 90% success rate for valid format
- **Address Validation**: Mock geocoding responses
- **Website Validation**: 75% success rate simulation

### **When to Use:**
- 🧪 **Development & Testing**
- 🎓 **Learning & Demonstration**
- 🚀 **Quick Prototyping**
- 💰 **No API Costs**

---

## 🌐 **API Mode (Production)**

### **What It Does:**
- ✅ **Real External APIs**: Live calls to actual services
- ✅ **Live Data Validation**: Real-time verification
- ✅ **Production Ready**: Full functionality
- ✅ **Accurate Results**: Real provider data
- ✅ **Cost Effective**: Pay-per-use API pricing

### **Required APIs:**
- **NPI Registry**: Free government API
- **Google Maps**: Address validation and geocoding
- **Twilio**: Phone number validation
- **OpenAI**: LLM-powered reasoning (optional)

### **When to Use:**
- 🏥 **Production Deployment**
- 📊 **Real Data Validation**
- 🔍 **Accurate Provider Verification**
- 💼 **Client Demonstrations**

---

## 🔧 **Configuration Commands**

### **Basic Commands**
```bash
# Check current status
python config.py status

# Switch to mock mode
python config.py mode mock

# Switch to API mode
python config.py mode api

# Reset to defaults
python config.py reset
```

### **API Management**
```bash
# Enable specific API
python config.py enable npi_registry
python config.py enable google_maps
python config.py enable twilio
python config.py enable openai

# Disable specific API
python config.py disable npi_registry

# Toggle API on/off
python config.py toggle twilio
```

### **API Key Setup**
```bash
# Interactive API key setup
python config.py setup
```

---

## 📊 **System Status Examples**

### **Mock Mode Status**
```
🏥 Healthcare Provider Validation System - Configuration
============================================================
📊 Current Mode: MOCK
🔌 Enabled APIs: None
🚫 Disabled APIs: npi_registry, google_maps, twilio, openai
📈 Total APIs: 4

🎭 Mock Mode Features:
  • Simulated API responses
  • Realistic delays and success rates
  • No external API calls
  • Perfect for development and testing
```

### **API Mode Status**
```
🏥 Healthcare Provider Validation System - Configuration
============================================================
📊 Current Mode: API
🔌 Enabled APIs: npi_registry, google_maps, twilio, openai
🚫 Disabled APIs: None
📈 Total APIs: 4

🌐 API Mode Features:
  • Real external API calls
  • Live data validation
  • Production-ready functionality
  • Requires valid API keys
```

---

## 🚀 **Running the System**

### **Method 1: Smart Launcher**
```bash
# Automatically detects configuration and runs
python run_system.py
```

### **Method 2: Direct Streamlit**
```bash
# Run dashboard directly
streamlit run src/dashboard/app.py --server.port 8501
```

### **Method 3: Windows Batch**
```bash
# Easy mode switching
switch_mode.bat mock    # Mock mode
switch_mode.bat api     # API mode
switch_mode.bat status  # Check status
```

---

## 🔑 **API Key Configuration**

### **Environment Variables**
Create a `.env` file with your API keys:
```bash
# NPI Registry (Free - no key required)
NPI_REGISTRY_URL=https://npiregistry.cms.hhs.gov/api/

# Google Maps API
GOOGLE_MAPS_API_KEY=your_google_maps_key_here

# Twilio API
TWILIO_ACCOUNT_SID=your_twilio_sid_here
TWILIO_AUTH_TOKEN=your_twilio_token_here

# OpenAI API (Optional)
OPENAI_API_KEY=your_openai_key_here
```

### **Interactive Setup**
```bash
# Run interactive API key setup
python config.py setup
```

---

## 🧪 **Testing Both Modes**

### **Test Mock Mode**
```bash
# Switch to mock mode
python config.py mode mock

# Run system test
python test_system.py

# Launch dashboard
python run_system.py
```

### **Test API Mode**
```bash
# Switch to API mode
python config.py mode api

# Set up API keys
python config.py setup

# Run system test
python test_system.py

# Launch dashboard
python run_system.py
```

---

## 💡 **Pro Tips**

### **Development Workflow**
1. **Start with Mock Mode**: Perfect for development
2. **Test with Real APIs**: Switch to API mode for testing
3. **Deploy in API Mode**: Production deployment

### **Cost Management**
- **Mock Mode**: $0 cost, unlimited usage
- **API Mode**: Pay-per-use, typically $0.005-$0.05 per call

### **Performance**
- **Mock Mode**: Faster (no network calls)
- **API Mode**: Slower (real network calls) but more accurate

### **Reliability**
- **Mock Mode**: 100% reliable (no external dependencies)
- **API Mode**: Depends on external service availability

---

## 🎯 **Use Cases**

### **Mock Mode - Perfect For:**
- 🧪 **Development & Testing**
- 🎓 **Educational Demonstrations**
- 🚀 **Rapid Prototyping**
- 💰 **Cost-Conscious Development**
- 🔒 **Offline Development**

### **API Mode - Perfect For:**
- 🏥 **Production Healthcare Systems**
- 📊 **Real Provider Data Validation**
- 🔍 **Accurate Directory Management**
- 💼 **Client Demonstrations**
- 🌐 **Live Data Integration**

---

## 🚨 **Troubleshooting**

### **Common Issues**

#### **1. API Mode Not Working**
```bash
# Check API keys
python config.py status

# Set up API keys
python config.py setup

# Test specific API
python config.py enable npi_registry
```

#### **2. Mock Mode Too Slow**
```bash
# Check mock settings
python config.py status

# Adjust mock settings in system_config.json
```

#### **3. Configuration Issues**
```bash
# Reset configuration
python config.py reset

# Check configuration file
cat system_config.json
```

---

## 🎉 **Success!**

You now have a flexible system that can run in both mock and API modes! 

- **🎭 Mock Mode**: Perfect for development and testing
- **🌐 API Mode**: Perfect for production and real data validation
- **🔄 Easy Switching**: Change modes with simple commands
- **💰 Cost Control**: Use mock mode to avoid API costs
- **🚀 Production Ready**: Switch to API mode when ready

**Happy validating!** 🏥✨






