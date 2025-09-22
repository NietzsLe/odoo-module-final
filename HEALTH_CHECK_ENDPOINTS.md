# 🔗 VNFIELD HEALTH CHECK ENDPOINTS

## 📋 **Overview**

VNField server cung cấp các health check endpoints để cho các server khác kiểm tra trạng thái hoạt động của server hiện tại. Tất cả endpoints đều trả về HTTP 200 status code và không yêu cầu authentication.

## 🌐 **Available Endpoints**

### **1. Health Check Endpoint**

- **URL**: `/vnfield/health`
- **Method**: `GET`
- **Auth**: None required
- **Purpose**: Basic health check với JSON response

#### **Response Example:**

```json
{
  "status": "ok",
  "message": "VNField server is active and running",
  "server": "vnfield",
  "timestamp": "2025-09-17 10:30:00"
}
```

### **2. Simple Ping Endpoint**

- **URL**: `/vnfield/ping`
- **Method**: `GET`
- **Auth**: None required
- **Purpose**: Minimal connectivity test

#### **Response Example:**

```
pong
```

### **3. Detailed Status Endpoint**

- **URL**: `/vnfield/status`
- **Method**: `GET`
- **Auth**: None required
- **Purpose**: Detailed server information

#### **Response Example:**

```json
{
  "status": "active",
  "server_name": "VNField Server",
  "application": "vnfield",
  "version": "17.0.2.0.0",
  "database": "vnfield_db",
  "uptime": "running",
  "endpoints": {
    "health": "/vnfield/health",
    "ping": "/vnfield/ping",
    "status": "/vnfield/status"
  },
  "timestamp": "2025-09-17 10:30:00"
}
```

## 🔧 **Usage Examples**

### **From Subcontractor Server Check:**

```python
import requests

def check_vnfield_server(server_url):
    """Check if VNField server is active"""
    try:
        response = requests.get(f"{server_url}/vnfield/health", timeout=5)
        if response.status_code == 200:
            return True, "Server is active"
        else:
            return False, f"Server responded with {response.status_code}"
    except Exception as e:
        return False, f"Connection failed: {str(e)}"

# Usage
server_url = "https://vnfield-server.com"
is_active, message = check_vnfield_server(server_url)
print(f"Server status: {message}")
```

### **From External Monitoring:**

```bash
# Simple curl check
curl -X GET https://vnfield-server.com/vnfield/ping

# Detailed status check
curl -X GET https://vnfield-server.com/vnfield/status

# Health check with JSON
curl -X GET https://vnfield-server.com/vnfield/health
```

### **From JavaScript/Node.js:**

```javascript
async function checkVNFieldServer(serverUrl) {
  try {
    const response = await fetch(`${serverUrl}/vnfield/health`);

    if (response.status === 200) {
      const data = await response.json();
      console.log("Server is active:", data.message);
      return true;
    } else {
      console.log("Server responded with status:", response.status);
      return false;
    }
  } catch (error) {
    console.log("Connection failed:", error.message);
    return false;
  }
}

// Usage
checkVNFieldServer("https://vnfield-server.com");
```

## 🛡️ **Security Features**

### **No Authentication Required:**

- Endpoints are designed for external monitoring
- No sensitive information exposed
- Safe to call from any system

### **Error Handling:**

- Always returns HTTP 200 (even on internal errors)
- Graceful degradation if system components fail
- Minimal information disclosure

### **Rate Limiting:**

- No built-in rate limiting (rely on server configuration)
- Lightweight endpoints with minimal resource usage

## 🎯 **Integration with Subcontractor Model**

Health check endpoints được thiết kế để work với `representative_url` field trong subcontractor model:

```python
# In subcontractor model:
def action_check_server_status(self):
    """Check server status using health endpoint"""
    if not self.representative_url:
        return self._show_notification('error', 'No server URL configured')

    try:
        # Use health endpoint for comprehensive check
        health_url = f"{self.representative_url.rstrip('/')}/vnfield/health"
        response = requests.get(health_url, timeout=5)

        if response.status_code == 200:
            data = response.json()
            message = f"✅ {data.get('message', 'Server is active')}"
            return self._show_notification('success', message)
        else:
            message = f"⚠️ Server responded with status {response.status_code}"
            return self._show_notification('warning', message)

    except Exception as e:
        message = f"❌ Connection failed: {str(e)}"
        return self._show_notification('error', message)
```

## 📊 **Monitoring and Alerting**

### **External Monitoring Setup:**

```bash
# Create monitoring script
#!/bin/bash
SERVER_URL="https://vnfield-server.com"
RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" $SERVER_URL/vnfield/ping)

if [ $RESPONSE -eq 200 ]; then
    echo "VNField server is UP"
else
    echo "VNField server is DOWN (HTTP $RESPONSE)"
    # Send alert notification
fi
```

### **Health Check Integration:**

- Use with load balancers for health checks
- Integrate with monitoring systems (Nagios, Zabbix, etc.)
- Set up automated alerts based on endpoint responses

## 🔧 **Troubleshooting**

### **Common Issues:**

1. **Endpoint Not Found (404):**

   - Verify VNField addon is installed and activated
   - Check if server is running on correct port
   - Ensure controllers are properly loaded

2. **Connection Refused:**

   - Server may be down or restarting
   - Check firewall settings
   - Verify network connectivity

3. **Timeout Issues:**
   - Server may be overloaded
   - Network latency problems
   - Increase timeout values in client code

### **Testing Endpoints:**

```python
# Test all endpoints
import requests

base_url = "https://your-vnfield-server.com"
endpoints = ['/vnfield/ping', '/vnfield/health', '/vnfield/status']

for endpoint in endpoints:
    try:
        response = requests.get(f"{base_url}{endpoint}", timeout=5)
        print(f"{endpoint}: HTTP {response.status_code}")
        if endpoint != '/vnfield/ping':
            print(f"  Response: {response.json()}")
        else:
            print(f"  Response: {response.text}")
    except Exception as e:
        print(f"{endpoint}: ERROR - {str(e)}")
```

---

**🎯 These endpoints provide reliable health checking capabilities for distributed VNField server monitoring.**
