# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class MarketCapacityProfile(models.Model):
    """
    🏗️ MODEL: Hồ sơ năng lực của contractor
    - Mô tả khả năng, kinh nghiệm của contractor
    - Được sử dụng để match với requirement
    """
    _name = 'vnfield.market.capacity.profile'
    _description = 'Capacity Profile - Hồ sơ năng lực'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'
    _rec_name = 'title'

    # ═══════════════════════════════════════════
    # ▶ BASIC FIELDS
    # ═══════════════════════════════════════════
    
    title = fields.Char(
        string='Tiêu đề hồ sơ',
        required=True,
        help='Tiêu đề mô tả ngắn gọn về năng lực'
    )
    
    description = fields.Html(
        string='Mô tả chi tiết',
        help='Mô tả chi tiết về năng lực và kinh nghiệm'
    )
    
    contractor_id = fields.Many2one(
        'vnfield.contractor',
        string='Nhà thầu',
        required=True,
        default=lambda self: self._get_current_contractor(),
        help='Nhà thầu sở hữu hồ sơ năng lực này'
    )
    
    state = fields.Selection([
        ('draft', 'Nháp'),
        ('active', 'Hoạt động'),
        ('inactive', 'Tạm dừng')
    ], string='Trạng thái', default='draft', tracking=True)
    
    # ═══════════════════════════════════════════
    # ▶ CAPACITY DETAILS
    # ═══════════════════════════════════════════
    
    work_category = fields.Selection([
        ('construction', 'Thi công xây dựng'),
        ('design', 'Thiết kế'),
        ('consulting', 'Tư vấn'),
        ('supervision', 'Giám sát'),
        ('survey', 'Khảo sát'),
        ('testing', 'Thí nghiệm'),
        ('other', 'Khác')
    ], string='Lĩnh vực chuyên môn', required=True)
    
    skill_ids = fields.Many2many(
        'vnfield.skill',
        'capacity_skill_rel',
        'capacity_id',
        'skill_id',
        string='Kỹ năng chuyên môn'
    )
    
    experience_years = fields.Integer(
        string='Kinh nghiệm (năm)',
        help='Số năm kinh nghiệm trong lĩnh vực'
    )
    
    team_size = fields.Integer(
        string='Quy mô đội ngũ',
        help='Số lượng nhân viên có thể tham gia dự án'
    )
    
    # ═══════════════════════════════════════════
    # ▶ BUSINESS CAPACITY
    # ═══════════════════════════════════════════
    
    budget_capacity_min = fields.Monetary(
        string='Ngân sách tối thiểu',
        currency_field='currency_id',
        help='Ngân sách dự án tối thiểu có thể đảm nhận'
    )
    
    budget_capacity_max = fields.Monetary(
        string='Ngân sách tối đa',
        currency_field='currency_id',
        help='Ngân sách dự án tối đa có thể đảm nhận'
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        string='Tiền tệ',
        default=lambda self: self.env.company.currency_id
    )
    
    # ═══════════════════════════════════════════
    # ▶ AVAILABILITY
    # ═══════════════════════════════════════════
    
    available_from = fields.Date(
        string='Có thể bắt đầu từ',
        help='Ngày sớm nhất có thể bắt đầu dự án mới'
    )
    
    max_project_duration = fields.Integer(
        string='Thời gian dự án tối đa (tháng)',
        help='Thời gian dài nhất có thể cam kết cho một dự án'
    )
    
    current_workload = fields.Selection([
        ('low', 'Thấp (0-30%)'),
        ('medium', 'Trung bình (30-70%)'),
        ('high', 'Cao (70-90%)'),
        ('full', 'Đầy tải (90-100%)')
    ], string='Mức độ bận rộn hiện tại', default='low')
    
    # ═══════════════════════════════════════════
    # ▶ QUALIFICATIONS
    # ═══════════════════════════════════════════
    
    certifications = fields.Text(
        string='Chứng chỉ & Bằng cấp',
        help='Các chứng chỉ, bằng cấp chuyên môn'
    )
    
    completed_projects = fields.Integer(
        string='Dự án đã hoàn thành',
        help='Số lượng dự án tương tự đã hoàn thành'
    )
    
    reference_projects = fields.Text(
        string='Dự án tham chiếu',
        help='Danh sách các dự án tiêu biểu đã thực hiện'
    )
    
    # ═══════════════════════════════════════════
    # ▶ LOCATION & PREFERENCES
    # ═══════════════════════════════════════════
    
    service_locations = fields.Text(
        string='Khu vực phục vụ',
        help='Các khu vực có thể cung cấp dịch vụ'
    )
    
    preferred_project_types = fields.Text(
        string='Loại dự án ưu tiên',
        help='Các loại dự án mong muốn tham gia'
    )
    
    # ═══════════════════════════════════════════
    # ▶ MATCHING & BIDDING
    # ═══════════════════════════════════════════
    
    requirement_ids = fields.Many2many(
        'vnfield.market.requirement',
        'requirement_capacity_match_rel',
        'capacity_id',
        'requirement_id',
        string='Yêu cầu phù hợp',
        help='Các yêu cầu mà hồ sơ này phù hợp'
    )
    
    received_invitation_ids = fields.One2many(
        'vnfield.market.bid.invitation',
        'capacity_profile_id',
        string='Lời mời đã nhận'
    )
    
    submitted_bid_ids = fields.One2many(
        'vnfield.market.bid',
        'capacity_profile_id',
        string='Hồ sơ dự thầu đã gửi'
    )
    
    # ═══════════════════════════════════════════
    # ▶ COMPUTED FIELDS
    # ═══════════════════════════════════════════
    
    match_count = fields.Integer(
        string='Số lượng match',
        compute='_compute_match_count'
    )
    
    invitation_count = fields.Integer(
        string='Lời mời nhận được',
        compute='_compute_invitation_count'
    )
    
    bid_count = fields.Integer(
        string='Hồ sơ đã gửi',
        compute='_compute_bid_count'
    )
    
    # ═══════════════════════════════════════════
    # ▶ COMPUTE METHODS
    # ═══════════════════════════════════════════
    
    def _compute_match_count(self):
        for record in self:
            record.match_count = len(record.requirement_ids)
    
    def _compute_invitation_count(self):
        for record in self:
            record.invitation_count = len(record.received_invitation_ids)
    
    def _compute_bid_count(self):
        for record in self:
            record.bid_count = len(record.submitted_bid_ids)
    
    # ═══════════════════════════════════════════
    # ▶ HELPER METHODS
    # ═══════════════════════════════════════════
    
    def _get_current_contractor(self):
        """Lấy contractor của user hiện tại"""
        if self.env.user.contractor_id:
            return self.env.user.contractor_id.id
        return False
    
    # ═══════════════════════════════════════════
    # ▶ VALIDATION
    # ═══════════════════════════════════════════
    
    @api.constrains('budget_capacity_min', 'budget_capacity_max')
    def _check_budget_capacity(self):
        for record in self:
            if record.budget_capacity_min and record.budget_capacity_max:
                if record.budget_capacity_min > record.budget_capacity_max:
                    raise ValidationError(_("Ngân sách tối đa phải lớn hơn ngân sách tối thiểu"))
    
    # ═══════════════════════════════════════════
    # ▶ ACTIONS
    # ═══════════════════════════════════════════
    
    def action_activate(self):
        """Kích hoạt hồ sơ năng lực"""
        self.state = 'active'
        self.action_find_matches()
    
    def action_find_matches(self):
        """Tìm kiếm requirement phù hợp"""
        self.ensure_one()
        
        # Tìm requirement phù hợp dựa trên các tiêu chí
        domain = [
            ('state', 'in', ['published', 'matching']),
            ('work_category', '=', self.work_category),
            ('contractor_id', '!=', self.contractor_id.id)  # Không match với chính mình
        ]
        
        # Lọc theo kỹ năng
        if self.skill_ids:
            domain.append(('skill_requirements', 'in', self.skill_ids.ids))
        
        # Lọc theo kinh nghiệm
        if self.experience_years:
            domain.append(('required_experience_years', '<=', self.experience_years))
        
        # Lọc theo ngân sách
        if self.budget_capacity_min:
            domain.append(('budget_min', '>=', self.budget_capacity_min))
        if self.budget_capacity_max:
            domain.append(('budget_max', '<=', self.budget_capacity_max))
        
        matches = self.env['vnfield.market.requirement'].search(domain)
        self.requirement_ids = matches
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'message': f'Tìm thấy {len(matches)} yêu cầu phù hợp!',
                'type': 'success',
            }
        }
    
    def action_view_matches(self):
        """Xem danh sách requirement phù hợp"""
        return {
            'name': _('Yêu cầu phù hợp'),
            'type': 'ir.actions.act_window',
            'res_model': 'vnfield.market.requirement',
            'view_mode': 'tree,form',
            'domain': [('id', 'in', self.requirement_ids.ids)],
            'context': {'default_capacity_profile_id': self.id}
        }
    
    def action_submit_bid(self):
        """Mở wizard để gửi hồ sơ dự thầu"""
        return {
            'name': _('Gửi hồ sơ dự thầu'),
            'type': 'ir.actions.act_window',
            'res_model': 'vnfield.market.bid.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_capacity_profile_id': self.id,
                'default_requirement_ids': self.requirement_ids.ids
            }
        }

    def action_view_invitations(self):
        """Xem danh sách lời mời đã nhận"""
        return {
            'name': _('Lời mời đã nhận'),
            'type': 'ir.actions.act_window',
            'res_model': 'vnfield.market.bid.invitation',
            'view_mode': 'tree,form',
            'domain': [('capacity_profile_id', '=', self.id)],
            'context': {'default_capacity_profile_id': self.id}
        }
    
    def action_view_bids(self):
        """Xem danh sách hồ sơ dự thầu đã gửi"""
        return {
            'name': _('Hồ sơ dự thầu đã gửi'),
            'type': 'ir.actions.act_window',
            'res_model': 'vnfield.market.bid',
            'view_mode': 'tree,form',
            'domain': [('capacity_profile_id', '=', self.id)],
            'context': {'default_capacity_profile_id': self.id}
        }
