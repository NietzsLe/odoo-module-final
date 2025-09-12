# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import AccessError

# ===========================================
# =      👤 EXTEND RES.USERS MODEL           =
# ===========================================

class ResUsers(models.Model):

    _inherit = 'res.users'
    # Định nghĩa lại trường name cho res.users: Char, required, lưu trực tiếp
    name = fields.Char(
        related='partner_id.name',
        store=True,
        help='Tên hiển thị của người dùng (không related partner)'
    )
    
    contractor_id = fields.Many2one('vnfield.contractor', string='Contractor')
    external_id = fields.Char(string='External ID', help='ID trên hệ tích hợp nếu đã đăng ký')
    external_login = fields.Char(string='External Login')
    external_password = fields.Char(string='External Password')
    user_type = fields.Selection([
        ('internal', 'Internal - Nội bộ'),
        ('external', 'External - Bên ngoài'),
        ('shared', 'Shared - Liên nhà thầu')
    ], string='User Type', compute='_compute_user_type', store=True)

    # 🎯 VNField Groups: Field riêng cho VNField groups với domain filter
    vnfield_groups_id = fields.Many2many(
        'res.groups',
        'vnfield_res_users_groups_rel',  # Custom relation table
        'user_id',
        'group_id', 
        string='Nhóm Quyền VNField',
        domain=lambda self: self._get_vnfield_groups_domain(),
        help='Chọn các nhóm quyền VNField cho người dùng này'
    )
    # ─────────────────────────────────────────────
    # ▶ FIELD LOGIN INPUT GIẢ (KHÔNG LƯU DB)
    # ─────────────────────────────────────────────
    login_input = fields.Char(
        string='Login (Input)',
        compute='_compute_login_input',
        inverse='_inverse_login_input',
        store=False,
        help='Trường nhập liệu login giả, dùng cho giao diện. Khi lưu sẽ gán vào login thật.'
    )
    
    @api.onchange('login_input')
    def _onchange_login_input_sync_login(self):
        """
        ĐỒNG BỘ GIAO DIỆN: Khi nhập login_input trên giao diện, cập nhật luôn login thật (2 chiều UI)
        """
        for rec in self:
            if rec.login_input:
                rec.login = rec.login_input

    @api.depends('login')
    def _compute_login_input(self):
        for rec in self:
            rec.login_input = rec.login

    def _inverse_login_input(self):
        for rec in self:
            if rec.login_input:
                rec.login = rec.login_input


    @api.model 
    def _sync_vnfield_groups_to_groups_id(self):
        """
        🔄 ĐỒNG BỘ: Đồng bộ vnfield_groups_id vào groups_id
        - Thêm các group VNField được chọn vào groups_id
        - Giữ nguyên các group khác đã có
        """
        for user in self:
            # Thêm các vnfield groups vào groups_id (không xóa groups cũ)
            user.groups_id = user.groups_id | user.vnfield_groups_id
            
    @api.model
    def write(self, vals):
        """
        ✏️ OVERRIDE WRITE: Đồng bộ vnfield_groups_id vào groups_id khi có thay đổi
        """
        result = super().write(vals)
        if 'vnfield_groups_id' in vals:
            self._sync_vnfield_groups_to_groups_id()
        return result

    @api.model
    def _get_vnfield_groups_domain(self):
        """
        🎯 DOMAIN: Trả về domain cho groups_id field  
        - Chỉ hiển thị các group thuộc VNField category
        """
        category = self.env.ref('vnfield.module_category_vnfield', raise_if_not_found=False)
        if category:
            return [('category_id', '=', category.id)]
        return [('id', '=', False)]  # Không có category thì không hiển thị gì

    @api.depends('contractor_id', 'contractor_id.contractor_type')
    def _compute_user_type(self):
        for record in self:
            record.user_type = record.contractor_id.contractor_type if record.contractor_id else 'internal'

    @api.model
    def create(self, vals):
        """
        Override create method để đảm bảo user được tạo đúng cách
        khi tạo user từ contractor form
        """
        # 💡 ĐỒNG BỘ login_input → login nếu có
        if vals.get('login_input'):
            vals['login'] = vals['login_input']
        # ...existing code...
        print(f"DEBUG: User creation vals: {vals}")
        
        # �📧 EMAIL FALLBACK: Nếu không có login thì sử dụng email
        if not vals.get('login'):
            if vals.get('email') and vals.get('email') != False:
                vals['login'] = vals['email']
                print(f"DEBUG: Using email as login: {vals['email']}")
            else:
                print("DEBUG: No login or email provided, raising error")
                raise ValueError("Login field or Email is required for creating users")
        
        # 🎯 SIMPLIFIED: Let Odoo handle partner creation automatically
        # res.users sẽ tự động tạo partner nếu cần, không cần tạo manual
        # Loại bỏ logic tạo partner phức tạp để tránh lỗi validation
        
        print(f"DEBUG: Final vals before super(): {vals}")
        user = super(ResUsers, self).create(vals)
        
        # 🛡️ ENSURE BASIC GROUPS: Đảm bảo user có quyền cơ bản
        self._ensure_basic_groups(user)
        
        return user

    @api.model
    def _ensure_basic_groups(self, user):
        """
        🛡️ ĐẢM BẢO QUYỀN CƠ BẢN: Thêm các group cơ bản cho user
        - Internal User group cho quyền truy cập cơ bản
        """
        basic_group = self.env.ref('base.group_user', raise_if_not_found=False)
        if basic_group and basic_group not in user.groups_id:
            user.groups_id = user.groups_id | basic_group

    def write(self, vals):
        """
        ✏️ OVERRIDE WRITE: Merge toàn bộ logic kiểm tra quyền, đồng bộ group, đồng bộ login_input
        
        Logic:
        - Nếu user không có contractor → có thể edit
        - Nếu user có contractor → current user phải cùng contractor mới được edit
        - Đồng bộ login_input → login nếu có
        - Đồng bộ vnfield_groups_id vào groups_id khi có thay đổi
        """
        # 💡 ĐỒNG BỘ login_input → login nếu có
        if vals.get('login_input'):
            vals['login'] = vals['login_input']

        # 🔒 PERMISSION CHECK: Kiểm tra quyền edit cho từng user
        for user in self:
            if not user.can_current_user_edit():
                raise AccessError(
                    _("Access Denied: You can only edit users from the same contractor or users without contractor assignment.")
                )

        # 📨 ĐỒNG BỘ LOGIN = EMAIL KHI CẬP NHẬT EMAIL (nếu login chưa có trong vals hoặc login cũ == email cũ)
        if 'email' in vals:
            for user in self:
                old_email = user.email or False
                old_login = user.login or False
                new_email = vals['email']
                if ('login' not in vals) and (old_login == old_email):
                    vals['login'] = new_email

        # Gọi super để thực hiện ghi dữ liệu
        result = super().write(vals)

        # 🔄 ĐỒNG BỘ VNFIELD GROUPS: Nếu có thay đổi vnfield_groups_id thì đồng bộ vào groups_id
        if 'vnfield_groups_id' in vals:
            self._sync_vnfield_groups_to_groups_id()

        return result

    # ─────────────────────────────────────────────
    # ▶ PROJECT ASSIGNMENT ACTIONS
    # ─────────────────────────────────────────────

    def can_current_user_add_to_project(self):
        """
        🔒 HELPER METHOD: Kiểm tra current user có thể add user này vào project không
        
        Returns:
            bool: True nếu current user có thể add user này vào project
        """
        current_user = self.env.user
        
        # Kiểm tra current user có contractor không
        if not current_user.contractor_id:
            return False
            
        # Kiểm tra user đang xem có contractor không  
        if not self.contractor_id:
            return False
            
        # So sánh contractor của current user và user đang xem
        return current_user.contractor_id.id == self.contractor_id.id

    def can_current_user_edit(self):
        """
        ✏️ HELPER METHOD: Kiểm tra current user có thể edit user này không
        
        Logic:
        - Nếu user không có contractor → có thể edit
        - Nếu user có contractor → current user phải cùng contractor mới được edit
        
        Returns:
            bool: True nếu current user có thể edit user này
        """
        current_user = self.env.user
        
        # Kiểm tra user đang edit có contractor không
        if not self.contractor_id:
            # User không có contractor → có thể edit
            return True
            
        # User có contractor → kiểm tra current user có cùng contractor không
        if not current_user.contractor_id:
            # Current user không có contractor nhưng user đang edit có → không được edit
            return False
            
        # So sánh contractor của current user và user đang edit
        return current_user.contractor_id.id == self.contractor_id.id

    def action_add_to_project(self):
        """
        📂 ACTION: Thêm user vào Project với kiểm tra permission
        
        Kiểm tra permission trước khi cho phép thực hiện action
        """
        # 🔒 PERMISSION CHECK: Kiểm tra current user có quyền add user này không
        if not self.can_current_user_add_to_project():
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'message': 'You can only add users from the same contractor to projects!',
                    'type': 'warning',
                }
            }

    def action_register_user(self):
        """
        📝 ACTION: Đăng ký user vào hệ thống external
        
        Logic:
        - Kiểm tra user là external/shared và chưa được đăng ký
        - Produce message đến pubsub service để gửi thông tin user tới external system
        - Hiển thị notification thành công/thất bại
        
        Returns:
            dict: Action result (notification về việc gửi message)
        """
        for record in self:
            # Kiểm tra điều kiện: chỉ cho phép external/shared user
            if record.user_type not in ['external', 'shared']:
                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'message': 'Only external/shared users can be registered!',
                        'type': 'warning',
                    }
                }
            
            # Kiểm tra đã được đăng ký chưa
            if record.external_id:
                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'message': f'User {record.name} is already registered with external ID: {record.external_id}',
                        'type': 'warning',
                    }
                }
            
            # Produce message đến external system
            try:
                # Chuẩn bị message data
                message_data = {
                    'action': 'register_user',
                    'destination': 'external_system',
                    'user_data': {
                        'name': record.name,
                        'login': record.login,
                        'email': record.email,
                        'contractor_id': record.contractor_id.id if record.contractor_id else None,
                        'contractor_external_id': record.contractor_id.external_id if record.contractor_id else None,
                        'user_type': record.user_type,
                    },
                    'vals': {
                        'id': record.id,
                        'name': record.name,
                        'login': record.login,
                        'email': record.email,
                    },
                    'extra': {
                        'timestamp': fields.Datetime.now().isoformat(),
                        'source_contractor': record.contractor_id.external_id if record.contractor_id else None,
                    }
                }
                
                # Get topic từ config
                config_param = self.env['ir.config_parameter'].sudo()
                topic = config_param.get_param('vnfield.produce_topic', 'user_registration')
                
                # Produce message
                pubsub_service = self.env['vnfield.pubsub.service']
                result = pubsub_service.produce_message(topic, message_data)
                
                if result and result.get('success'):
                    return {
                        'type': 'ir.actions.client',
                        'tag': 'display_notification',
                        'params': {
                            'message': f'Registration request for {record.name} sent successfully to external system!',
                            'type': 'success',
                        }
                    }
                else:
                    return {
                        'type': 'ir.actions.client',
                        'tag': 'display_notification',
                        'params': {
                            'message': f'Failed to send registration request: {result.get("error", "Unknown error") if result else "Service unavailable"}',
                            'type': 'error',
                        }
                    }
                    
            except Exception as e:
                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'message': f'Error sending registration request: {str(e)}',
                        'type': 'error',
                    }
                }

    def consume(self):
        """
        Consume message from pubsub_service, xử lý qua message_handler callback.
        """
        config_param = self.env['ir.config_parameter'].sudo()
        topic = config_param.get_param('vnfield.consume_topic', 'default_topic')
        pubsub_service = self.env['vnfield.pubsub.service']
        # Truyền message_handler làm callback cho consume_message
        return pubsub_service.consume_message(topic, timeout=30, callback=self.message_handler)

    def message_handler(self, headers, value):
        """
    Xử lý message: kiểm tra destination, tìm contractor, chia nhánh action name để gọi handler_* với handle_type='consume'.
        """
        destination = value.get('destination')
        if not destination:
            return {'result': 'no_destination'}
        Contractor = self.env['vnfield.contractor']
        contractor = Contractor.search([
            ('contractor_type', '=', 'shared'),
            ('external_id', '=', destination)
        ], limit=1)
        if not contractor:
            return {'result': 'destination_not_found'}
        action_name = value.get('action')
        vals = value.get('vals', {})
        extra = value.get('extra', {})
        if action_name == 'write':
            return self.handler_write(vals, handle_type='consume', extra=extra)
        elif action_name == 'create':
            return self.handler_create(vals, handle_type='consume', extra=extra)
        elif action_name == 'delete':
            return self.handler_delete(handle_type='consume', extra=extra)
        elif action_name == 'register_user':
            return self.handler_register_user(handle_type='consume', extra=extra)
        elif action_name == 'add_to_project':
            project_id = value.get('project_id')
            return self.handler_add_to_project(handle_type='consume', project_id=project_id, extra=extra)
        else:
            return {'result': 'unknown_action', 'action': action_name}

