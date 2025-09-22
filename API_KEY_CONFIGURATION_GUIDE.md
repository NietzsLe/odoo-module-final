# 🔐 API KEY CONFIGURATION GUIDE

## 📋 Overview

Theo tài liệu chính thức của Odoo 17, để sử dụng External API một cách an toàn, bạn nên sử dụng **API Keys** thay vì password. API Keys cung cấp cùng mức độ truy cập nhưng an toàn hơn và có thể thu hồi độc lập.

## 🔧 How to Generate API Key

### Step 1: Access User Preferences

1. **Login** vào Odoo instance mà bạn muốn tích hợp
2. Click vào **avatar/profile** ở góc trên bên phải
3. Chọn **"Preferences"** hoặc **"My Profile"**

### Step 2: Open Account Security

1. Trong user preferences, click tab **"Account Security"**
2. Tìm section **"API Keys"**
3. Click button **"New API Key"**

### Step 3: Create API Key

1. **Description**: Nhập mô tả rõ ràng (ví dụ: "VNField Contractor Integration")
2. Click **"Generate Key"**
3. **Copy the key** ngay lập tức và lưu trữ an toàn
4. ⚠️ **Warning**: Key sẽ chỉ hiển thị một lần duy nhất!

### Step 4: Configure in VNField

Sử dụng thông tin này trong **Contractor Representative Configuration**:

```
Integration Server URL: https://your-odoo-server.com
Integration Database: your_database_name
Integration Username: your_username
Integration API Key: [API key vừa tạo]
```

## 🔒 Security Best Practices

### ✅ DO:

- **Store API keys securely** như password
- **Use descriptive names** để dễ quản lý
- **Delete unused keys** khi không cần thiết
- **Regenerate keys** nếu có nghi ngờ bị lộ

### ❌ DON'T:

- **Share API keys** trong plain text
- **Store in code repository** hoặc logs
- **Use same key** cho nhiều integrations
- **Forget to delete** khi ngừng sử dụng

## 🧪 Testing Connection

### Connection Test Flow:

1. **Basic connectivity**: Test `/xmlrpc/2/common` endpoint
2. **Server version**: Get Odoo server information
3. **Authentication**: Verify username + API key combination
4. **Permission check**: Test access to target model

### Expected Results:

```
✅ Successfully connected to Odoo 17.0 and authenticated as UID 1
```

## 🔧 Technical Implementation

### XML-RPC Authentication:

```python
import xmlrpc.client

# Common endpoint for authentication
common = xmlrpc.client.ServerProxy('https://server.com/xmlrpc/2/common')

# Authenticate with API key (replaces password)
uid = common.authenticate(
    'database_name',    # database
    'username',         # username
    'api_key_here',     # API key (NOT password)
    {}                  # context
)
```

### Object endpoint for method calls:

```python
# Object endpoint for method execution
models = xmlrpc.client.ServerProxy('https://server.com/xmlrpc/2/object')

# Execute model methods
result = models.execute_kw(
    'database_name',        # database
    uid,                    # user id from authentication
    'api_key_here',         # API key
    'vnfield.contractor',   # model
    'register',             # method
    [contractor_data],      # positional args
    {}                      # keyword args
)
```

## 🚨 Troubleshooting

### Common Issues:

#### 1. Authentication Failed

- ✅ **Check**: Username correct?
- ✅ **Check**: Database name correct?
- ✅ **Check**: API key copied completely?
- ✅ **Check**: User has necessary permissions?

#### 2. Connection Failed

- ✅ **Check**: Server URL accessible?
- ✅ **Check**: Network connectivity?
- ✅ **Check**: SSL certificates valid?

#### 3. Permission Denied

- ✅ **Check**: User has access to `vnfield.contractor` model?
- ✅ **Check**: `register` method exists?
- ✅ **Check**: Security groups configured?

## 📊 API Key Management

### View Existing Keys:

1. **Preferences → Account Security**
2. **View active keys** với descriptions
3. **Delete unused keys** khi cần

### Key Lifecycle:

```
Created → Active → [Optional: Regenerated] → Deleted
```

### Rotation Strategy:

- **Regular rotation**: Mỗi 6-12 tháng
- **Immediate rotation**: Khi có nghi ngờ security breach
- **Planned rotation**: Khi thay đổi team/staff

## 🎯 Integration Benefits

### Security Advantages:

- ✅ **No password exposure** trong integration code
- ✅ **Granular control** - có thể thu hồi từng key
- ✅ **Audit trail** - track key usage
- ✅ **Zero UI access** - keys không thể login via web

### Operational Benefits:

- ✅ **Easy management** - create/delete as needed
- ✅ **Multiple integrations** - separate keys per service
- ✅ **Clear identification** - descriptive names
- ✅ **Standard compliance** - follows Odoo best practices

**🎉 Your integration is now secure and follows Odoo 17 best practices!**
