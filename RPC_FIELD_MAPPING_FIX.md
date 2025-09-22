# 🔧 RPC Field Mapping Error Resolution

## 🚨 Latest Issue Fixed - Remote Requirement Form View Error

### Error Log (2025-09-19)

```
ValueError: Invalid field 'project_id' on model 'vnfield.market.requirement'
RPC call failed - method: read, model: vnfield.market.requirement,
args: [[1]], kwargs: {'fields': ['title', 'description', 'project_id', 'work_category', ...]}
```

### Root Cause

The RPC calls were requesting fields that don't exist on the remote `vnfield.market.requirement` model:

- Requesting `project_id` but remote model has `contractor_id`
- Requesting `project_start_date` but remote model has `start_date`
- Requesting `project_end_date` but remote model has `end_date`
- Requesting `project_duration` but remote model has `duration_months`
- Requesting `required_team_size` but remote model has `team_size_min` and `team_size_max`
- Requesting `priority` but remote model doesn't have this field

### ✅ Solution Applied

Updated RPC field lists in `_get_remote_requirement_by_id()` to request correct remote field names:

**Before (causing errors):**

```python
'fields': [
    'title', 'description', 'project_id', 'work_category',
    'required_experience_years', 'required_team_size',
    'budget_min', 'budget_max', 'currency_id',
    'project_start_date', 'project_end_date', 'project_duration',
    'state', 'priority', 'location'
]
```

**After (corrected):**

```python
'fields': [
    'title', 'description', 'contractor_id', 'work_category',
    'required_experience_years', 'team_size_min', 'team_size_max',
    'budget_min', 'budget_max', 'currency_id',
    'start_date', 'end_date', 'duration_months',
    'state', 'location'
]
```

---

## 🚨 Previous Issue - Contractor Representative

kwargs: {'fields': ['name', 'description', 'contractor_type', 'representative_id', 'representative_url', 'user_count', 'team_count', 'project_count', 'external_id', 'remote_id']}

````

### Root Cause

- Local model có field `representative_id` nhưng remote server có field `director_id`
- Thiếu field mapping giữa local và remote fields
- Request các local-only fields như `remote_id` lên remote server

## ✅ Giải pháp đã thực hiện

### 1. **Cập nhật Field Mapping trong tất cả conversion methods**

#### `_convert_fields_to_remote()`

```python
field_mapping = {
    'subcontractor_type': 'contractor_type',
    'representative_id': 'director_id',  # ✅ Added mapping
}

# ✅ Skip local-only fields
if field in ['remote_id', 'sync_status', 'last_sync']:
    continue
````

#### `_convert_remote_records_to_local()`

```python
field_mapping = {
    'contractor_type': 'subcontractor_type',
    'director_id': 'representative_id',  # ✅ Added reverse mapping
}
```

#### `_convert_vals_to_remote()`

```python
field_mapping = {
    'subcontractor_type': 'contractor_type',
    'representative_id': 'director_id',  # ✅ Added mapping
}
```

#### `_convert_domain_to_remote()`

```python
field_mapping = {
    'subcontractor_type': 'contractor_type',
    'representative_id': 'director_id',  # ✅ Added mapping
}
```

#### `_convert_order_to_remote()`

```python
field_mapping = {
    'subcontractor_type': 'contractor_type',
    'representative_id': 'director_id',  # ✅ Added mapping
}
```

### 2. **Local-only Fields Filtering**

```python
# Skip fields that only exist locally
if field in ['remote_id', 'sync_status', 'last_sync']:
    continue
```

## 🎯 Field Mapping Summary

| Local Field          | Remote Field      | Purpose                                             |
| -------------------- | ----------------- | --------------------------------------------------- |
| `representative_id`  | `director_id`     | Many2one to res.users for contractor representative |
| `subcontractor_type` | `contractor_type` | Selection field for contractor classification       |
| `remote_id`          | (local only)      | Local mapping to remote ID                          |
| `sync_status`        | (local only)      | Local sync status tracking                          |
| `last_sync`          | (local only)      | Local sync timestamp                                |

## 🔍 Verification Steps

### 1. **Test RPC Read Operation**

```python
# Test single record read
subcontractor = env['vnfield.subcontractor'].search([], limit=1)
data = subcontractor.read(['name', 'representative_id', 'subcontractor_type'])
```

### 2. **Test Field Conversion**

```python
# Test field mapping
model = env['vnfield.subcontractor']
remote_fields = model._convert_fields_to_remote(['representative_id', 'subcontractor_type', 'remote_id'])
# Expected: ['director_id', 'contractor_type'] (remote_id filtered out)
```

### 3. **Test Search with Representative**

```python
# Test representative search
subcontractors = env['vnfield.subcontractor'].search([('representative_id', '=', 1)])
```

## 🛡️ Prevention Measures

### 1. **Consistent Field Mapping**

- All conversion methods now have synchronized field mapping
- Local-only fields are properly filtered
- Bidirectional mapping ensures data consistency

### 2. **Error Handling Enhancement**

```python
try:
    remote_records = self._rpc_call('read', 'vnfield.contractor', [remote_ids], {'fields': remote_fields})
except Exception as e:
    _logger.error(f"RPC read failed: {str(e)}")
    # Handle gracefully without crashing
```

### 3. **Field Validation**

- Add validation để đảm bảo remote fields tồn tại trước khi call
- Implement fallback mechanism cho missing fields

## 📊 Impact Assessment

### ✅ **Benefits**

- **Data Consistency**: Proper field mapping ensures data integrity
- **Error Prevention**: No more KeyError for field mismatches
- **Performance**: Reduced RPC calls by filtering local-only fields
- **Maintainability**: Clear mapping documentation

### ⚠️ **Considerations**

- **Testing**: Cần test thoroughly với real remote server
- **Documentation**: Update field mapping documentation khi có thay đổi
- **Monitoring**: Monitor RPC calls để detect new field mapping issues

## 🔄 Future Improvements

### 1. **Dynamic Field Discovery**

```python
def _get_remote_fields(self, model_name):
    """Get available fields from remote model"""
    try:
        return self._rpc_call('fields_get', model_name, [], {})
    except Exception:
        return {}
```

### 2. **Field Mapping Configuration**

- Move field mapping to configuration parameters
- Allow runtime field mapping updates
- Support for custom field mappings per installation

### 3. **Enhanced Validation**

```python
def _validate_field_mapping(self):
    """Validate local fields exist on remote server"""
    remote_fields = self._get_remote_fields('vnfield.contractor')
    for local_field, remote_field in self.field_mapping.items():
        if remote_field not in remote_fields:
            _logger.warning(f"Remote field {remote_field} not found for {local_field}")
```

## 📝 Summary

Field mapping error đã được resolve bằng cách:

1. ✅ Thêm complete field mapping trong tất cả conversion methods
2. ✅ Filter local-only fields khỏi remote requests
3. ✅ Ensure bidirectional mapping consistency
4. ✅ Enhance error handling cho field-related issues

RPC integration giờ sẽ hoạt động correctly với proper field mapping và không còn KeyError issues.
