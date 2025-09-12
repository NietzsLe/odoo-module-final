# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class MarketBidInvitation(models.Model):
    """
    📨 MODEL: Lời mời dự thầu
    - Được gửi từ contractor có requirement đến contractor có capacity profile
    """
    _name = 'vnfield.market.bid.invitation'
    _description = 'Bid Invitation - Lời mời dự thầu'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'
    _rec_name = 'title'

    # ═══════════════════════════════════════════
    # ▶ BASIC FIELDS
    # ═══════════════════════════════════════════
    
    title = fields.Char(
        string='Tiêu đề lời mời',
        compute='_compute_title',
        store=True
    )
    
    requirement_id = fields.Many2one(
        'vnfield.market.requirement',
        string='Yêu cầu',
        required=True
    )
    
    capacity_profile_id = fields.Many2one(
        'vnfield.market.capacity.profile',
        string='Hồ sơ năng lực',
        required=True
    )
    
    sender_contractor_id = fields.Many2one(
        'vnfield.contractor',
        string='Nhà thầu gửi',
        related='requirement_id.contractor_id',
        store=True
    )
    
    receiver_contractor_id = fields.Many2one(
        'vnfield.contractor',
        string='Nhà thầu nhận',
        related='capacity_profile_id.contractor_id',
        store=True
    )
    
    state = fields.Selection([
        ('sent', 'Đã gửi'),
        ('viewed', 'Đã xem'),
        ('accepted', 'Đã chấp nhận'),
        ('declined', 'Đã từ chối'),
        ('expired', 'Đã hết hạn')
    ], string='Trạng thái', default='sent', tracking=True)
    
    # ═══════════════════════════════════════════
    # ▶ INVITATION DETAILS
    # ═══════════════════════════════════════════
    
    message = fields.Html(
        string='Lời nhắn',
        help='Lời nhắn kèm theo lời mời'
    )
    
    deadline = fields.Datetime(
        string='Hạn chót phản hồi',
        help='Thời hạn cuối cùng để phản hồi lời mời'
    )
    
    special_terms = fields.Text(
        string='Điều kiện đặc biệt',
        help='Các điều kiện, yêu cầu đặc biệt cho lời mời này'
    )
    
    proposed_budget = fields.Monetary(
        string='Ngân sách đề xuất',
        currency_field='currency_id',
        help='Ngân sách đề xuất cho dự án'
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        string='Tiền tệ',
        default=lambda self: self.env.company.currency_id
    )
    
    # ═══════════════════════════════════════════
    # ▶ RESPONSE TRACKING
    # ═══════════════════════════════════════════
    
    viewed_date = fields.Datetime(
        string='Ngày xem',
        help='Thời điểm lời mời được xem'
    )
    
    response_date = fields.Datetime(
        string='Ngày phản hồi',
        help='Thời điểm phản hồi lời mời'
    )
    
    response_message = fields.Html(
        string='Tin nhắn phản hồi',
        help='Tin nhắn phản hồi từ người nhận'
    )
    
    # ═══════════════════════════════════════════
    # ▶ RELATED BID
    # ═══════════════════════════════════════════
    
    bid_id = fields.Many2one(
        'vnfield.market.bid',
        string='Hồ sơ dự thầu',
        help='Hồ sơ dự thầu được tạo từ lời mời này'
    )
    
    # ═══════════════════════════════════════════
    # ▶ COMPUTED FIELDS
    # ═══════════════════════════════════════════
    
    is_expired = fields.Boolean(
        string='Đã hết hạn',
        compute='_compute_is_expired'
    )
    
    days_to_deadline = fields.Integer(
        string='Ngày còn lại',
        compute='_compute_days_to_deadline'
    )
    
    # ═══════════════════════════════════════════
    # ▶ COMPUTE METHODS
    # ═══════════════════════════════════════════
    
    @api.depends('requirement_id', 'capacity_profile_id')
    def _compute_title(self):
        for record in self:
            if record.requirement_id and record.capacity_profile_id:
                record.title = f"Mời dự thầu: {record.requirement_id.title}"
            else:
                record.title = "Lời mời dự thầu"
    
    @api.depends('deadline')
    def _compute_is_expired(self):
        now = fields.Datetime.now()
        for record in self:
            record.is_expired = record.deadline and record.deadline < now
    
    @api.depends('deadline')
    def _compute_days_to_deadline(self):
        now = fields.Datetime.now()
        for record in self:
            if record.deadline:
                delta = record.deadline - now
                record.days_to_deadline = delta.days
            else:
                record.days_to_deadline = 0
    
    # ═══════════════════════════════════════════
    # ▶ ACTIONS
    # ═══════════════════════════════════════════
    
    def action_mark_viewed(self):
        """Đánh dấu lời mời đã được xem"""
        if self.state == 'sent':
            self.state = 'viewed'
            self.viewed_date = fields.Datetime.now()
    
    def action_accept(self):
        """Chấp nhận lời mời và tạo hồ sơ dự thầu"""
        self.ensure_one()
        
        # Tạo hồ sơ dự thầu
        bid_vals = {
            'requirement_id': self.requirement_id.id,
            'capacity_profile_id': self.capacity_profile_id.id,
            'invitation_id': self.id,
            'proposed_budget': self.proposed_budget,
        }
        
        bid = self.env['vnfield.market.bid'].create(bid_vals)
        
        # Cập nhật trạng thái
        self.state = 'accepted'
        self.response_date = fields.Datetime.now()
        self.bid_id = bid.id
        
        return {
            'name': _('Hồ sơ dự thầu'),
            'type': 'ir.actions.act_window',
            'res_model': 'vnfield.market.bid',
            'res_id': bid.id,
            'view_mode': 'form',
            'target': 'current'
        }
    
    def action_decline(self):
        """Từ chối lời mời"""
        return {
            'name': _('Từ chối lời mời'),
            'type': 'ir.actions.act_window',
            'res_model': 'vnfield.market.bid.invitation.decline.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_invitation_id': self.id}
        }
    
    def action_view_requirement(self):
        """Xem chi tiết requirement"""
        return {
            'name': _('Chi tiết yêu cầu'),
            'type': 'ir.actions.act_window',
            'res_model': 'vnfield.market.requirement',
            'res_id': self.requirement_id.id,
            'view_mode': 'form',
            'target': 'current'
        }
    
    # ═══════════════════════════════════════════
    # ▶ AUTOMATED ACTIONS
    # ═══════════════════════════════════════════
    
    @api.model
    def _cron_expire_invitations(self):
        """Cron job để đánh dấu các lời mời hết hạn"""
        expired_invitations = self.search([
            ('state', 'in', ['sent', 'viewed']),
            ('deadline', '<', fields.Datetime.now())
        ])
        expired_invitations.write({'state': 'expired'})
