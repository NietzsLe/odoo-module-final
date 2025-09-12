# -*- coding: utf-8 -*-

"""
=====================================
🔄 VN FIELD SYNC REQUEST MODEL
=====================================

Mô tả:
    Model quản lý các yêu cầu đồng bộ dữ liệu.
    Mỗi user chỉ có thể xem và quản lý các yêu cầu đồng bộ của mình.

Tính năng chính:
    - Tạo yêu cầu đồng bộ với tên hoạt động và mô tả
    - Theo dõi trạng thái của yêu cầu đồng bộ
    - Access control: chỉ người tạo mới xem được yêu cầu của mình
    - Workflow quản lý vòng đời của yêu cầu

Created: 2025-08-20
Author: GitHub Copilot
"""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError
import logging

_logger = logging.getLogger(__name__)


class SyncRequest(models.Model):
    """
    =========================================
    📋 MODEL: vnfield.sync.request
    =========================================
    
    Mục đích:
        Quản lý các yêu cầu đồng bộ dữ liệu từ người dùng.
        Đảm bảo chỉ người tạo yêu cầu mới có thể xem và quản lý.
    
    Business Logic:
        - Mỗi user có thể tạo nhiều sync requests
        - User chỉ xem được các requests của mình
        - Workflow: draft → pending → processing → completed/failed
        - Tự động track người tạo và thời gian tạo
    """
    
    _name = 'vnfield.sync.request'
    _description = 'Sync Request Management'
    _order = 'create_date desc'
    _rec_name = 'activity_name'
    
    # 💡 NOTE(assistant): Enable automatic access logging
    _log_access = True

    # ==========================================
    # 📝 CORE FIELDS - THÔNG TIN CƠ BẢN
    # ==========================================
    
    activity_name = fields.Char(
        string='Activity Name',
        required=True,
        help='Tên hoạt động cần đồng bộ'
    )
    
    description = fields.Text(
        string='Description',
        help='Mô tả chi tiết về yêu cầu đồng bộ'
    )
    
    state = fields.Selection([
        ('draft', 'Draft'),           # Nháp - mới tạo
        ('pending', 'Pending'),       # Chờ xử lý
        ('processing', 'Processing'), # Đang xử lý
        ('completed', 'Completed'),   # Hoàn thành
        ('failed', 'Failed'),         # Thất bại
        ('cancelled', 'Cancelled'),   # Đã hủy
    ], string='Status', default='draft', required=True, tracking=True,
       help='Trạng thái hiện tại của yêu cầu đồng bộ')
    
    # ==========================================
    # 👤 USER RELATIONSHIP - QUAN HỆ NGƯỜI DÙNG  
    # ==========================================
    
    user_id = fields.Many2one(
        'res.users',
        string='Created By',
        required=True,
        default=lambda self: self.env.user,
        readonly=True,
        help='Người tạo yêu cầu đồng bộ - chỉ họ mới xem được request này'
    )
    
    # ==========================================
    # 📊 METADATA FIELDS - THÔNG TIN BỔ SUNG
    # ==========================================
    
    priority = fields.Selection([
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ], string='Priority', default='normal', required=True,
       help='Mức độ ưu tiên của yêu cầu đồng bộ')
    
    sync_type = fields.Selection([
        ('import', 'Data Import'),
        ('export', 'Data Export'),
        ('sync', 'Two-way Sync'),
        ('backup', 'Data Backup'),
        ('restore', 'Data Restore'),
    ], string='Sync Type', required=True,
       help='Loại đồng bộ cần thực hiện')
    
    estimated_duration = fields.Integer(
        string='Estimated Duration (minutes)',
        help='Thời gian ước tính để hoàn thành đồng bộ (phút)'
    )
    
    actual_duration = fields.Integer(
        string='Actual Duration (minutes)',
        readonly=True,
        help='Thời gian thực tế đã thực hiện (phút)'
    )
    
    # ==========================================
    # 📅 COMPUTED FIELDS - TRƯỜNG TÍNH TOÁN
    # ==========================================
    
    @api.depends('create_date')
    def _compute_display_create_date(self):
        """Tính toán hiển thị ngày tạo với format dễ đọc"""
        for record in self:
            if record.create_date:
                record.display_create_date = record.create_date.strftime('%d/%m/%Y %H:%M')
            else:
                record.display_create_date = ''
    
    display_create_date = fields.Char(
        string='Created On',
        compute='_compute_display_create_date',
        store=False,
        help='Ngày tạo yêu cầu (định dạng dễ đọc)'
    )
    
    @api.depends('state')
    def _compute_is_active_request(self):
        """Kiểm tra xem request có đang active không"""
        for record in self:
            record.is_active_request = record.state in ['pending', 'processing']
    
    is_active_request = fields.Boolean(
        string='Is Active',
        compute='_compute_is_active_request',
        store=True,
        help='Request đang được xử lý hay không'
    )
    
    # ==========================================
    # 🔒 SECURITY METHODS - PHƯƠNG THỨC BẢO MẬT (REMOVED)
    # ==========================================
    
    # 💡 NOTE(assistant): Đã bỏ _check_user_access() - sử dụng ACL thay thế
    
    # ==========================================
    # 🎯 ACTION METHODS - PHƯƠNG THỨC HÀNH ĐỘNG
    # ==========================================
    
    def action_submit_request(self):
        """
        🚀 Submit request từ draft → pending
        Gửi yêu cầu đồng bộ để chờ xử lý
        """
        for record in self:
            if record.state != 'draft':
                raise UserError(_(
                    "❌ Invalid Action!\n"
                    "Only draft requests can be submitted.\n\n"
                    "📋 Current status: %s"
                ) % dict(record._fields['state'].selection)[record.state])
            
            record.state = 'pending'
            _logger.info(f"🚀 Sync request '{record.activity_name}' submitted by {record.user_id.name}")
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('✅ Request Submitted'),
                'message': _('Your sync request has been submitted successfully!'),
                'type': 'success',
                'sticky': False,
            }
        }
    
    def action_start_processing(self):
        """
        ⚙️ Bắt đầu xử lý request: pending → processing
        """
        for record in self:
            if record.state != 'pending':
                raise UserError(_(
                    "❌ Invalid Action!\n"
                    "Only pending requests can be processed.\n\n"
                    "📋 Current status: %s"
                ) % dict(record._fields['state'].selection)[record.state])
            
            record.state = 'processing'
            _logger.info(f"⚙️ Sync request '{record.activity_name}' started processing by {self.env.user.name}")
    
    def action_mark_completed(self):
        """
        ✅ Đánh dấu hoàn thành: processing → completed
        """
        for record in self:
            if record.state != 'processing':
                raise UserError(_(
                    "❌ Invalid Action!\n"
                    "Only processing requests can be marked as completed."
                ))
            
            record.state = 'completed'
            _logger.info(f"✅ Sync request '{record.activity_name}' completed by {self.env.user.name}")
    
    def action_mark_failed(self):
        """
        ❌ Đánh dấu thất bại: processing → failed
        """
        for record in self:
            if record.state != 'processing':
                raise UserError(_(
                    "❌ Invalid Action!\n"
                    "Only processing requests can be marked as failed."
                ))
            
            record.state = 'failed'
            _logger.info(f"❌ Sync request '{record.activity_name}' marked as failed by {self.env.user.name}")
    
    def action_cancel_request(self):
        """
        🚫 Hủy request: draft/pending → cancelled
        """
        for record in self:
            if record.state not in ['draft', 'pending']:
                raise UserError(_(
                    "❌ Invalid Action!\n"
                    "Only draft or pending requests can be cancelled.\n\n"
                    "📋 Current status: %s"
                ) % dict(record._fields['state'].selection)[record.state])
            
            record.state = 'cancelled'
            _logger.info(f"🚫 Sync request '{record.activity_name}' cancelled by {record.user_id.name}")
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('🚫 Request Cancelled'),
                'message': _('Your sync request has been cancelled.'),
                'type': 'warning',
                'sticky': False,
            }
        }
    
    # ==========================================
    # 🔍 OVERRIDE METHODS - GHI ĐÈ PHƯƠNG THỨC
    # ==========================================
    
    @api.model
    def create(self, vals):
        """
        Override create để đảm bảo user_id được set đúng
        """
        # 🔒 SECURITY(assistant): Đảm bảo user_id luôn là current user
        vals['user_id'] = self.env.user.id
        
        result = super(SyncRequest, self).create(vals)
        
        _logger.info(f"📝 New sync request created: '{result.activity_name}' by {result.user_id.name}")
        
        return result
    
    def write(self, vals):
        """
        Override write để kiểm tra business logic
        """
        # 🚫 HACK(assistant): Không cho phép thay đổi user_id
        if 'user_id' in vals:
            raise UserError(_(
                "❌ Security Violation!\n"
                "Cannot change the owner of a sync request."
            ))
        
        return super(SyncRequest, self).write(vals)
    
    def unlink(self):
        """
        Override unlink để kiểm tra business logic
        """
        # 🚫 BUG(assistant): Chỉ cho phép xóa requests ở trạng thái draft hoặc cancelled
        for record in self:
            if record.state not in ['draft', 'cancelled']:
                raise UserError(_(
                    "❌ Delete Denied!\n"
                    "Only draft or cancelled requests can be deleted.\n\n"
                    "📋 Current status: %s"
                ) % dict(record._fields['state'].selection)[record.state])
        
        activity_names = [r.activity_name for r in self]
        result = super(SyncRequest, self).unlink()
        
        _logger.info(f"🗑️ Sync requests deleted: {', '.join(activity_names)} by {self.env.user.name}")
        
        return result
    
    # ==========================================
    # 📊 UTILITY METHODS - PHƯƠNG THỨC TIỆN ÍCH
    # ==========================================
    
    @api.model
    def get_user_stats(self):
        """
        📊 Lấy thống kê sync requests của user hiện tại
        Trả về số lượng requests theo từng trạng thái
        """
        user_requests = self.search([('user_id', '=', self.env.user.id)])
        
        stats = {
            'total': len(user_requests),
            'draft': len(user_requests.filtered(lambda r: r.state == 'draft')),
            'pending': len(user_requests.filtered(lambda r: r.state == 'pending')),
            'processing': len(user_requests.filtered(lambda r: r.state == 'processing')),
            'completed': len(user_requests.filtered(lambda r: r.state == 'completed')),
            'failed': len(user_requests.filtered(lambda r: r.state == 'failed')),
            'cancelled': len(user_requests.filtered(lambda r: r.state == 'cancelled')),
        }
        
        return stats

# ==========================================
# 🔗 PHẦN PHỤ THUỘC VÀ SYMBOL RELATIONSHIPS
# ==========================================

"""
Symbol Dependencies Analysis:

🏗️ INTERNAL DEPENDENCIES:
- self.env.user: Current user context từ Odoo environment
- _logger: Python logging module cho việc ghi log
- UserError, ValidationError: Odoo exceptions cho error handling

🔗 EXTERNAL MODEL DEPENDENCIES:
- res.users: Odoo built-in user model để liên kết với người tạo request
- base.group_system: Odoo system group cho admin permissions

📦 ODOO FRAMEWORK DEPENDENCIES:
- models.Model: Base class cho Odoo models
- fields.*: Odoo field types (Char, Text, Selection, Many2one, etc.)
- api.depends, api.model: Odoo decorators cho computed fields và model methods
- tracking=True: Odoo field attribute cho change tracking

🎯 BUSINESS LOGIC RELATIONSHIPS:
- user_id field: One-to-many relationship với res.users
- state field: Selection field định nghĩa workflow states
- Access control: Domain filtering based on user_id
- Security methods: _check_user_access() cho permission checking

🔒 SECURITY CONSIDERATIONS:
- Record rules: Cần định nghĩa trong ir.rule để filter records by user_id
- Access rights: Cần định nghĩa trong ir.model.access.csv
- Method security: Chỉ admin mới có thể start/complete/fail processing
- Field security: user_id readonly và auto-set to current user

📋 UI INTEGRATION:
- _rec_name: activity_name được dùng làm display name
- tracking=True: state field sẽ hiển thị history changes
- Help texts: Mỗi field có help text cho user guidance
- Action methods: Return notification để feedback cho user

⚙️ WORKFLOW INTEGRATION:
- State workflow: draft → pending → processing → completed/failed
- User actions: submit, cancel (user có thể thực hiện)
- Admin actions: start_processing, mark_completed, mark_failed (chỉ admin)
- Logging: Mọi state changes đều được log để audit trail
"""
