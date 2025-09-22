# 🚨 XML-RPC CONNECTION TROUBLESHOOTING GUIDE

## ❌ "Unsupported XML-RPC Protocol" Error

### 🔍 **Common Causes:**

1. **❌ Not an Odoo Server**

   - Server URL points to non-Odoo application
   - Web server without XML-RPC support
   - Wrong application entirely

2. **❌ XML-RPC Disabled**

   - XML-RPC module not installed
   - XML-RPC endpoints blocked by configuration
   - Server misconfiguration

3. **❌ Wrong URL Format**

   - Including endpoint in base URL
   - Missing protocol (http/https)
   - Extra paths in URL

4. **❌ Server Issues**
   - Odoo server not running
   - Database not accessible
   - Internal server errors

## 🔧 **Step-by-Step Debugging:**

### **Step 1: Verify Server URL Format**

✅ **CORRECT formats:**

```
https://mycompany.odoo.com
http://192.168.1.100:8069
https://demo.odoo.com
```

❌ **INCORRECT formats:**

```
https://mycompany.odoo.com/xmlrpc/2/common  ← Don't include endpoint
mycompany.odoo.com                          ← Missing protocol
https://mycompany.odoo.com/web              ← Don't include /web
```

### **Step 2: Test Basic Connectivity**

```bash
# Test if server is reachable
curl -I https://your-server.com/web/database/list

# Expected: HTTP 200 OK response
```

### **Step 3: Manual XML-RPC Test**

```python
import xmlrpc.client

# Test server version
common = xmlrpc.client.ServerProxy('https://your-server.com/xmlrpc/2/common')
try:
    info = common.version()
    print("✅ Success:", info)
except Exception as e:
    print("❌ Error:", e)
```

### **Step 4: Check Odoo Server Logs**

Look for errors in Odoo server logs:

```bash
# Check Odoo logs
tail -f /var/log/odoo/odoo.log

# Common error patterns:
# - Database connection issues
# - XML-RPC module problems
# - Permission errors
```

## 🔧 **Common Solutions:**

### **1. For URL Issues:**

```python
# In VNField wizard, use ONLY base URL:
Integration Server URL: https://your-server.com
Database: your_database_name
Username: your_username
API Key: your_api_key
```

### **2. For SSL Issues:**

```python
# Try HTTP instead of HTTPS for testing:
Integration Server URL: http://your-server.com
```

### **3. For Self-Signed Certificates:**

```python
# In Python code, you might need:
import ssl
ssl._create_default_https_context = ssl._create_unverified_context
```

### **4. For Connection Refused:**

```bash
# Check if Odoo is running on correct port:
netstat -tlnp | grep :8069
```

## 🔍 **Using VNField Diagnostics:**

### **Enhanced Test Connection:**

1. Click **"🔗 Test Connection"** - Basic connectivity test
2. Click **"🔍 Diagnose"** - Comprehensive diagnostics

### **Diagnostic Results:**

```
🔍 Connection Diagnostics Results:

✅ URL Format: Valid
✅ DNS Resolution: server.com → 192.168.1.100
✅ HTTP Connectivity: Status 200
❌ XML-RPC Endpoint: Not an Odoo server
⚠️ Authentication: Credentials not configured
```

## 🛠️ **Server-Side Checks:**

### **1. Verify Odoo Installation:**

```bash
# Check Odoo process
ps aux | grep odoo

# Check XML-RPC endpoints
curl https://your-server.com/xmlrpc/2/common
```

### **2. Check Database Access:**

```sql
-- Connect to PostgreSQL
psql -U odoo -d your_database

-- Check if database exists
\l
```

### **3. Verify XML-RPC Module:**

```python
# In Odoo shell
import odoo
print(odoo.service.wsgi_server.application)  # Should show XML-RPC handlers
```

## 🎯 **Integration-Specific Issues:**

### **For Odoo.com (SaaS):**

```
URL Format: https://yourcompany.odoo.com
Database: yourcompany (usually same as subdomain)
Username: Your email address
API Key: Generated from User Preferences
```

### **For On-Premise Odoo:**

```
URL Format: http://your-server:8069 (or https with SSL)
Database: Your database name
Username: Your username
API Key: Generated from User Preferences
```

### **For Multi-Database Servers:**

```bash
# List available databases:
curl http://your-server:8069/web/database/list

# Result should show your database name
```

## 🚨 **Emergency Debugging:**

### **1. Quick Python Test:**

```python
import xmlrpc.client
import ssl

# Skip SSL verification for testing
ssl._create_default_https_context = ssl._create_unverified_context

# Test minimal connection
try:
    common = xmlrpc.client.ServerProxy('http://your-server:8069/xmlrpc/2/common')
    print(common.version())
    print("✅ Connection works!")
except Exception as e:
    print(f"❌ Error: {e}")
```

### **2. Telnet Test:**

```bash
# Test if port is open
telnet your-server 8069

# Should connect successfully
```

### **3. Browser Test:**

```
# Open in browser:
http://your-server:8069/web/database/list

# Should show database list or login page
```

## ✅ **Success Indicators:**

### **Working Connection:**

```
✅ Successfully connected to Odoo 17.0 and authenticated as UID 1
```

### **Server Responding:**

```
✅ Successfully connected to Odoo server version 17.0.
Configure database, username and API key for full authentication test.
```

## 🆘 **Still Having Issues?**

### **Collect This Information:**

1. **Exact server URL** you're trying to connect to
2. **Error message** from VNField diagnostics
3. **Odoo server version** and installation type
4. **Network environment** (local/cloud/VPN)
5. **Browser test results** for `/web/database/list`

### **Common Working Examples:**

```
# Odoo.com SaaS
URL: https://mycompany.odoo.com
DB: mycompany
User: admin@mycompany.com
API Key: abc123...

# Local Development
URL: http://localhost:8069
DB: my_database
User: admin
API Key: xyz789...

# On-Premise Server
URL: https://odoo.mycompany.com
DB: production
User: api_user
API Key: def456...
```

**🎯 Most issues are resolved by using the correct base URL format and ensuring the target server is actually running Odoo with XML-RPC enabled.**
