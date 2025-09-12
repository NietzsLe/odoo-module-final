# -*- coding: utf-8 -*-
from odoo import models, fields, api, _

# ===========================================
# =         🏢 CONTRACTOR MODEL             =
# ===========================================

class Contractor(models.Model):

    """
    Contractor model quản lý các nhà thầu nội bộ và bên ngoài.
    - Có thể là internal hoặc external contractor
    - Có external_id nếu đã đăng ký với ứng dụng tích hợp
    """
    _name = 'vnfield.contractor'
    _description = 'Contractor'

    name = fields.Char(string='Contractor Name', required=True)
    description = fields.Text(string='Description', help='Mô tả chi tiết về nhà thầu')
    external_id = fields.Char(string='External ID', help='ID trên hệ tích hợp nếu đã đăng ký')
    contractor_type = fields.Selection([
        ('internal', 'Internal - Nội bộ'),
        ('external', 'External - Bên ngoài'), 
        ('shared', 'Shared - Liên nhà thầu')
    ], string='Contractor Type', default='internal', required=True)
    
    project_director_ids_readonly = fields.Boolean(
        compute='_compute_project_director_ids_readonly',
        string='Readonly Project Directors',
        default=True
    )
    bidding_manager_ids_readonly = fields.Boolean(
        compute='_compute_bidding_manager_ids_readonly',
        string='Readonly Bidding Managers',
        default=True
    )
    director_id_readonly = fields.Boolean(
        compute='_compute_director_id_readonly',
        string='Readonly Director',
        default=True
    )


    # ─────────────────────────────────────────────
    # ▶ RELATIONSHIP FIELDS 
    # ─────────────────────────────────────────────

    # ─────────────────────────────────────────────
    # ▶ SPECIAL ROLES FIELDS
    # ─────────────────────────────────────────────
    director_id = fields.Many2one(
        'res.users',
        string='Director',
        help='Người chịu trách nhiệm chính của contractor này'
    )
    
    project_director_ids = fields.Many2many(
        'res.users',
        'contractor_project_director_rel',
        'contractor_id',
        'user_id',
        string='Project Directors',
        help='Các Project Director thuộc contractor này'
    )
    bidding_manager_ids = fields.Many2many(
        'res.users',
        'contractor_bidding_manager_rel',
        'contractor_id',
        'user_id',
        string='Bidding Managers',
        help='Các Bidding Manager thuộc contractor này'
    )
    user_ids = fields.One2many('res.users', 'contractor_id', string='Users')
    
    team_ids = fields.One2many(
        'vnfield.team', 
        'contractor_id', 
        string='Teams',
        help='Các teams thuộc contractor này'
    )
    
    project_ids = fields.Many2many(
        'vnfield.project',
        'project_contractor_rel',
        'contractor_id', 
        'project_id',
        string='Projects',
        help='Các projects mà contractor này tham gia'
    )
    
    # 📊 COMPUTED FIELDS: Counts để hiển thị trong kanban và buttons
    user_count = fields.Integer(
        string='User Count',
        compute='_compute_user_count',
        store=True,
        help='Số lượng users thuộc contractor này'
    )
    
    team_count = fields.Integer(
        string='Team Count',
        compute='_compute_team_count',
        store=True,
        help='Số lượng teams thuộc contractor này'
    )
    
    project_count = fields.Integer(
        string='Project Count', 
        compute='_compute_project_count',
        store=True,
        help='Số lượng projects mà contractor tham gia'
    )

    @api.model
    def write(self, vals):
        """
        ✏️ OVERRIDE WRITE: Log lại vals khi ghi dữ liệu vào contractor (debug)
        """
        print(f"[Contractor.write] vals: {vals}")
        return super().write(vals)
    
    @api.depends('director_id')
    def _compute_director_id_readonly(self):
        uid = self.env.uid
        for rec in self:
            # Chỉ readonly nếu record đã tồn tại và director_id khác uid
            if rec.id and rec.director_id and rec.director_id.id != uid:
                rec.director_id_readonly = True
            else:
                rec.director_id_readonly = False

    @api.model
    def create(self, vals):
        print(vals)
        if 'director_id' not in vals or not vals['director_id']:
            vals['director_id'] = self.env.uid
        return super().create(vals)

    @api.depends('director_id')
    def _compute_project_director_ids_readonly(self):
        uid = self.env.uid
        for rec in self:
            rec.project_director_ids_readonly = rec.director_id.id != uid

    @api.depends('director_id')
    def _compute_bidding_manager_ids_readonly(self):
        uid = self.env.uid
        for rec in self:
            rec.bidding_manager_ids_readonly = rec.director_id.id != uid

    @api.depends('user_ids')
    def _compute_user_count(self):
        """
        📊 COMPUTED FIELD: Tính số lượng users thuộc contractor
        Đảm bảo count chính xác cho hiển thị trong kanban view
        """
        for record in self:
            record.user_count = len(record.user_ids)
    
    @api.depends('team_ids')
    def _compute_team_count(self):
        """
        📊 COMPUTED FIELD: Tính số lượng teams thuộc contractor
        Sử dụng One2many relationship team_ids
        """
        for record in self:
            record.team_count = len(record.team_ids)
    
    @api.depends('project_ids')
    def _compute_project_count(self):
        """
        📊 COMPUTED FIELD: Tính số lượng projects mà contractor tham gia
        Sử dụng Many2many relationship project_ids
        """
        for record in self:
            record.project_count = len(record.project_ids)

    # ─────────────────────────────────────────────
    # ▶ ACTIONS: Các hành động người dùng có thể thực hiện
    # ─────────────────────────────────────────────

    def action_view_users(self):
        """
        👤 ACTION: Hiển thị tất cả users thuộc contractor này
        
        Returns:
            dict: Window action để hiển thị user kanban view
        """
        return {
            'type': 'ir.actions.act_window',
            'name': f'👤 View Users ({self.user_count})',
            'res_model': 'res.users',
            'view_mode': 'kanban,tree,form',
            'domain': [('contractor_id', '=', self.id)],
            'context': {'default_contractor_id': self.id},
            'target': 'current',
        }

    def action_view_projects(self):
        """
        📊 ACTION: Hiển thị tất cả projects mà contractor này tham gia
        
        Sử dụng Many2many relationship project_ids
        
        Returns:
            dict: Window action để hiển thị project kanban view
        """
        return {
            'type': 'ir.actions.act_window',
            'name': f'🏗️ View Projects ({self.project_count})',
            'res_model': 'vnfield.project',
            'view_mode': 'kanban,tree,form',
            'domain': [('id', 'in', self.project_ids.ids)],
            'context': {'default_contractor_id': self.id},
            'target': 'current',
        }
    
    def action_view_teams(self):
        """
        👥 ACTION: Hiển thị tất cả teams thuộc contractor này
        
        Sử dụng One2many relationship team_ids
        
        Returns:
            dict: Window action để hiển thị team kanban view
        """
        return {
            'type': 'ir.actions.act_window',
            'name': f'👥 View Teams ({self.team_count})',
            'res_model': 'vnfield.team',
            'view_mode': 'kanban,tree,form',
            'domain': [('id', 'in', self.team_ids.ids)],
            'context': {'default_contractor_id': self.id},
            'target': 'current',
        }

    def action_register_external(self):
        """
        🔧 ACTION: Đăng ký contractor với hệ thống tích hợp bên ngoài
        
        📝 TODO(user): Implement logic to register contractor with external system
        - Gọi API để đăng ký contractor
        - Lưu external_id nhận được từ API
        - Hiển thị thông báo thành công/thất bại
        
        Returns:
            dict: Action result (có thể là notification, redirect, etc.)
        """
        # 🕓 TEMP(assistant): Placeholder implementation - user sẽ cập nhật sau
        for record in self:
            if record.contractor_type == 'internal':
                continue
            
            # TODO: Implement external registration logic here
            # Example structure:
            # try:
            #     external_id = self._call_external_api_register(record)
            #     record.external_id = external_id
            #     return {
            #         'type': 'ir.actions.client',
            #         'tag': 'display_notification',
            #         'params': {
            #             'message': f'Contractor {record.name} registered successfully!',
            #             'type': 'success',
            #         }
            #     }
            # except Exception as e:
            #     return {
            #         'type': 'ir.actions.client', 
            #         'tag': 'display_notification',
            #         'params': {
            #             'message': f'Registration failed: {str(e)}',
            #             'type': 'danger',
            #         }
            #     }
            pass
