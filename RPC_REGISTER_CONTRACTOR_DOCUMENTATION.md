# 🌐 RPC REGISTER CONTRACTOR ENDPOINT DOCUMENTATION

## 📋 **Overview**

The `rpc_register_contractor` endpoint allows external systems to register contractors in VNField through XML-RPC calls. This endpoint provides a secure and standardized way for integration systems to create contractor records.

## 🎯 **Endpoint Information**

- **Model**: `vnfield.contractor`
- **Method**: `rpc_register_contractor`
- **Type**: `@api.model` (can be called without specific record)
- **Protocol**: XML-RPC via Odoo External API

## 📡 **How to Call the Endpoint**

### **From Contractor Representative Wizard:**

The wizard automatically calls this endpoint when registering with integration system.

### **From External System (Python):**

```python
import xmlrpc.client

# Setup connection
server_url = "https://your-odoo-server.com"
database = "your_database"
username = "your_username"
api_key = "your_api_key"

# XML-RPC endpoints
common = xmlrpc.client.ServerProxy(f'{server_url}/xmlrpc/2/common')
models = xmlrpc.client.ServerProxy(f'{server_url}/xmlrpc/2/object')

# Authenticate
uid = common.authenticate(database, username, api_key, {})

# Prepare contractor data
contractor_data = {
    'name': 'Example Contractor Co.',
    'description': 'Professional construction contractor',
    'contractor_type': 'external',  # or 'internal', 'shared'
    'external_id': 'EXT_001'  # Optional
}

# Call the endpoint
result = models.execute_kw(
    database, uid, api_key,
    'vnfield.contractor',
    'rpc_register_contractor',
    [contractor_data]
)

print("Registration result:", result)
```

### **From External System (JavaScript/Node.js):**

```javascript
const xmlrpc = require("xmlrpc");

// Setup connection
const commonClient = xmlrpc.createClient({
  host: "your-odoo-server.com",
  port: 443,
  path: "/xmlrpc/2/common",
  secure: true,
});

const objectClient = xmlrpc.createClient({
  host: "your-odoo-server.com",
  port: 443,
  path: "/xmlrpc/2/object",
  secure: true,
});

// Authenticate
commonClient.methodCall(
  "authenticate",
  ["your_database", "your_username", "your_api_key", {}],
  (err, uid) => {
    if (err) throw err;

    // Prepare contractor data
    const contractorData = {
      name: "Example Contractor Co.",
      description: "Professional construction contractor",
      contractor_type: "external",
      external_id: "EXT_001",
    };

    // Call the endpoint
    objectClient.methodCall(
      "execute_kw",
      [
        "your_database",
        uid,
        "your_api_key",
        "vnfield.contractor",
        "rpc_register_contractor",
        [contractorData],
      ],
      (err, result) => {
        if (err) throw err;
        console.log("Registration result:", result);
      }
    );
  }
);
```

## 📥 **Input Parameters**

### **contractor_data (dict):**

| Field             | Type    | Required | Description                                              |
| ----------------- | ------- | -------- | -------------------------------------------------------- |
| `name`            | string  | ✅ Yes   | Contractor company name                                  |
| `contractor_type` | string  | ✅ Yes   | Type: 'internal', 'external', or 'shared'                |
| `description`     | string  | ❌ No    | Company description and capabilities                     |
| `external_id`     | string  | ❌ No    | ID from external system (must be unique)                 |
| `director_id`     | integer | ❌ No    | User ID for director (uses current user if not provided) |

### **Example Input:**

```python
contractor_data = {
    'name': 'ABC Construction Co.',
    'description': 'Leading construction company specializing in commercial buildings',
    'contractor_type': 'external',
    'external_id': 'ABC_001'
}
```

## 📤 **Response Format**

### **Successful Response:**

```python
{
    'success': True,
    'contractor_id': 123,
    'message': 'Contractor "ABC Construction Co." registered successfully',
    'data': {
        'id': 123,
        'name': 'ABC Construction Co.',
        'description': 'Leading construction company...',
        'contractor_type': 'external',
        'external_id': 'ABC_001',
        'director_id': 1,
        'director_name': 'Admin User',
        'create_date': '2025-09-15T10:30:00'
    }
}
```

### **Error Response:**

```python
{
    'success': False,
    'contractor_id': None,
    'message': 'Missing required fields: name, contractor_type',
    'data': None
}
```

## ❌ **Error Scenarios**

### **1. Missing Required Fields:**

```python
# Input with missing name
contractor_data = {'contractor_type': 'external'}

# Response
{
    'success': False,
    'message': 'Missing required fields: name',
    'contractor_id': None,
    'data': None
}
```

### **2. Invalid Contractor Type:**

```python
# Input with invalid type
contractor_data = {
    'name': 'Test Co.',
    'contractor_type': 'invalid_type'
}

# Response
{
    'success': False,
    'message': 'Invalid contractor_type. Must be one of: internal, external, shared',
    'contractor_id': None,
    'data': None
}
```

### **3. Duplicate External ID:**

```python
# If external_id already exists
{
    'success': False,
    'message': 'Contractor with external_id "ABC_001" already exists (ID: 456)',
    'contractor_id': 456,
    'data': {
        'id': 456,
        'name': 'Existing Contractor',
        'external_id': 'ABC_001',
        'contractor_type': 'external'
    }
}
```

### **4. Duplicate Name:**

```python
# If contractor name already exists
{
    'success': False,
    'message': 'Contractor with name "ABC Construction Co." already exists (ID: 789)',
    'contractor_id': 789,
    'data': {
        'id': 789,
        'name': 'ABC Construction Co.',
        'external_id': 'DIFFERENT_001',
        'contractor_type': 'internal'
    }
}
```

## 🔧 **Integration Examples**

### **1. Basic Registration:**

```python
contractor_data = {
    'name': 'Simple Contractor',
    'contractor_type': 'external'
}
# Minimal required fields only
```

### **2. Full Registration:**

```python
contractor_data = {
    'name': 'Full Details Contractor',
    'description': 'Complete contractor information',
    'contractor_type': 'shared',
    'external_id': 'FULL_001'
}
# All optional fields included
```

### **3. With Specific Director:**

```python
contractor_data = {
    'name': 'Director Assigned Contractor',
    'contractor_type': 'internal',
    'director_id': 42  # Specific user ID
}
# Assigns specific user as director
```

## 🔒 **Security Considerations**

1. **Authentication Required**: Must authenticate with valid credentials before calling
2. **API Key Security**: Use API keys instead of passwords for external system integration
3. **Permission Checks**: Endpoint respects Odoo's access control rules
4. **Data Validation**: All input data is validated before processing
5. **Error Handling**: Comprehensive error handling prevents system crashes

## 🧪 **Testing the Endpoint**

### **In Odoo Shell:**

```python
# Access contractor model
contractor_model = env['vnfield.contractor']

# Test registration
test_data = {
    'name': 'Shell Test Contractor',
    'contractor_type': 'external',
    'external_id': 'SHELL_001'
}

result = contractor_model.rpc_register_contractor(test_data)
print("Result:", result)
```

### **Using VNField Wizard:**

1. Open **Settings > Contractor Representative Wizard**
2. Fill in contractor information and integration details
3. Click **"🔧 Test Connection"** to verify connectivity
4. Click **"📝 Register with Integration System"** to call the endpoint

## 🔍 **Troubleshooting**

### **Common Issues:**

1. **Authentication Failed**

   - Check username and API key
   - Verify user has necessary permissions
   - Ensure database name is correct

2. **Method Not Found**

   - Verify the model `vnfield.contractor` exists
   - Check if VNField addon is installed
   - Ensure method name is `rpc_register_contractor`

3. **Connection Issues**
   - Use XML-RPC troubleshooting guide
   - Check server URL format
   - Verify XML-RPC is enabled on target server

### **Debugging Tips:**

1. **Enable Logging:**

   ```python
   import logging
   _logger = logging.getLogger(__name__)
   _logger.setLevel(logging.DEBUG)
   ```

2. **Check Server Logs:**

   - Look for authentication errors
   - Check for validation failures
   - Monitor for system exceptions

3. **Test Connection First:**
   - Use the wizard's diagnostic tools
   - Verify basic XML-RPC connectivity
   - Test authentication separately

## 🎯 **Best Practices**

1. **Always Check Response**: Verify `success` field before processing data
2. **Handle Duplicates**: Check for existing contractors before registration
3. **Use External IDs**: Provide unique external_id for tracking
4. **Error Handling**: Implement proper error handling for all scenarios
5. **Logging**: Log all registration attempts for auditing
6. **Testing**: Test with various data combinations before production use

---

**📞 For support or questions about this endpoint, refer to the VNField documentation or contact the development team.**
