# 🔑 Integration Server Authentication Configuration Guide

## Tổng Quan

Subcontractor model sử dụng **username + API key authentication** để kết nối với integration server theo pattern chuẩn của contractor_representative_wizard.

## 📋 Cấu hình System Parameters

Để sử dụng authentication, bạn cần cấu hình các system parameters sau:

### 1. Truy cập System Parameters

```
Settings → Technical → System Parameters
```

### 2. Cấu hình các tham số bắt buộc

| Parameter Key                    | Description                          | Example Value                     |
| -------------------------------- | ------------------------------------ | --------------------------------- |
| `vnfield.integration_server_url` | URL của integration server           | `https://integration.example.com` |
| `vnfield.integration_database`   | Tên database trên integration server | `integration_db`                  |
| `vnfield.integration_username`   | Username để xác thực                 | `api_user`                        |
| `vnfield.integration_api_key`    | API key thay thế password            | `your-secret-api-key-here`        |

### 3. Các bước cấu hình chi tiết

#### Bước 1: Thêm URL server

```
Key: vnfield.integration_server_url
Value: https://your-integration-server.com
```

#### Bước 2: Thêm database name

```
Key: vnfield.integration_database
Value: your_database_name
```

#### Bước 3: Thêm username

```
Key: vnfield.integration_username
Value: api_user
```

#### Bước 4: Thêm API key

```
Key: vnfield.integration_api_key
Value: your-secure-api-key
```

## 🔧 Cách hoạt động của Username + API Key Authentication

### Authentication Flow

1. **Connection**: Kết nối đến integration server qua XML-RPC
2. **Server Info**: Lấy thông tin server version để verify Odoo instance
3. **Authentication**: Sử dụng username + API key thay vì password
   - Username: từ system parameter `vnfield.integration_username`
   - Password: API key từ system parameter `vnfield.integration_api_key`
4. **Authorization**: Server trả về UID nếu credentials hợp lệ
5. **RPC Calls**: Thực hiện các call với format `execute_kw(db, uid, api_key, model, method, args, kwargs)`

### Ưu điểm của Username + API Key Pattern

- **🔒 Bảo mật cao**: API key thay thế password truyền thống
- **👤 User Identity**: Vẫn maintain username để identify và audit
- **🔄 Key Rotation**: Có thể thay đổi API key mà không đổi username
- **📊 Audit Trail**: Theo dõi access pattern per user + key
- **⚡ Performance**: Authentication nhanh và reliable
- **🎯 Granular Access**: Có thể set quyền hạn khác nhau cho từng user/key combination
- **📚 Pattern Consistency**: Follow chuẩn của contractor_representative_wizard

## 🧪 Test Integration

### 1. Test qua Python Console

```python
# Mở Developer Mode → Technical → Python Code
subcontractor_model = env['vnfield.subcontractor']
result = subcontractor_model.test_integration_connection()
print(result)
```

### 2. Test qua UI

- Truy cập Subcontractor module
- Gọi action `test_integration_connection()`
- Kiểm tra notification message

### 3. Expected Results

- ✅ **Success**: "Connected to [URL] with username/API key successfully. Found X contractors."
- ❌ **Failure**: "Connection failed: [error_message]"

## 🔍 Troubleshooting

### Lỗi thường gặp

#### 1. "Integration username not configured"

```
Giải pháp: Thêm system parameter vnfield.integration_username
```

#### 2. "Integration API key not configured"

```
Giải pháp: Thêm system parameter vnfield.integration_api_key
```

#### 3. "Authentication failed with integration server"

```
Nguyên nhân: Username hoặc API key không hợp lệ hoặc hết hạn
Giải pháp: Kiểm tra và cập nhật username/API key
```

#### 3. "Failed to connect to integration server"

```
Nguyên nhân: URL server không đúng hoặc server offline
Giải pháp: Kiểm tra URL và trạng thái server
```

#### 6. RPC Call Failed

```
Nguyên nhân:
- Model 'vnfield.contractor' không tồn tại trên server
- Username/API key không có quyền truy cập model
- Network connectivity issues

Giải pháp:
- Kiểm tra model tồn tại trên integration server
- Xác minh quyền của username/API key
- Test network connectivity
```

## 📊 Monitoring & Logging

### Log Messages

Các RPC calls sẽ được log với format:

```
INFO: RPC call success - method: search, model: vnfield.contractor
ERROR: RPC call failed - method: search, model: vnfield.contractor, error: [details]
```

### Performance Monitoring

- Monitor RPC call response times
- Track authentication success/failure rates
- Monitor sync operations frequency

## 🔄 Migration từ Other Authentication Methods

Nếu trước đây bạn đã sử dụng authentication khác, cần:

1. **Thêm required parameters**:

   ```
   vnfield.integration_username
   vnfield.integration_api_key
   ```

2. **Keep existing parameters**:

   ```
   vnfield.integration_server_url
   vnfield.integration_database
   ```

3. **Test connection** để đảm bảo hoạt động đúng

## 🛡️ Security Best Practices

### Username + API Key Management

1. **Secure Storage**: Credentials được lưu trong system parameters (encrypted)
2. **Key Rotation**: Định kỳ thay đổi API key
3. **User Management**: Monitor username access patterns
4. **Monitoring**: Theo dõi usage pattern của username/API key combination
5. **Revocation**: Thu hồi ngay lập tức nếu có security incident

### Access Control

- Chỉ admin mới có quyền cấu hình system parameters
- Username/API key chỉ có quyền cần thiết trên integration server
- Không log sensitive credentials trong plain text

## 📞 Support

Nếu gặp vấn đề:

1. Kiểm tra system parameters configuration
2. Test connectivity với integration server
3. Xem log files để biết chi tiết lỗi
4. Liên hệ team để được hỗ trợ thêm
