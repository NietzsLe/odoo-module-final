# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class MarketBid(models.Model):
    """
    📄 MODEL: Hồ sơ dự thầu
    - Được tạo khi contractor submit bid cho requirement
    - Có thể được tạo từ invitation hoặc tự gửi
    """
    _name = 'vnfield.market.bid'
    _description = 'Market Bid - Hồ sơ dự thầu'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'
    _rec_name = 'title'

    # ═══════════════════════════════════════════
    # ▶ BASIC FIELDS
    # ═══════════════════════════════════════════
    
    title = fields.Char(
        string='Tiêu đề hồ sơ',
        compute='_compute_title',
        store=True
    )
    
    requirement_id = fields.Many2one(
        'vnfield.market.requirement',
        string='Yêu cầu dự thầu',
        required=True
    )
    
    capacity_profile_id = fields.Many2one(
        'vnfield.market.capacity.profile',
        string='Hồ sơ năng lực',
        required=True
    )
    
    bidder_contractor_id = fields.Many2one(
        'vnfield.contractor',
        string='Nhà thầu dự thầu',
        related='capacity_profile_id.contractor_id',
        store=True
    )
    
    requirement_owner_id = fields.Many2one(
        'vnfield.contractor',
        string='Chủ yêu cầu',
        related='requirement_id.contractor_id',
        store=True
    )
    
    invitation_id = fields.Many2one(
        'vnfield.market.bid.invitation',
        string='Lời mời dự thầu',
        help='Lời mời dẫn đến hồ sơ này (nếu có)'
    )
    
    state = fields.Selection([
        ('draft', 'Nháp'),
        ('submitted', 'Đã nộp'),
        ('under_review', 'Đang xem xét'),
        ('shortlisted', 'Được chọn'),
        ('rejected', 'Bị từ chối'),
        ('awarded', 'Trúng thầu'),
        ('withdrawn', 'Đã rút lui')
    ], string='Trạng thái', default='draft', tracking=True)
    
    # ═══════════════════════════════════════════
    # ▶ BID DETAILS
    # ═══════════════════════════════════════════
    
    cover_letter = fields.Html(
        string='Thư giới thiệu',
        help='Thư giới thiệu và cam kết của nhà thầu'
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
    
    proposed_timeline = fields.Integer(
        string='Thời gian thực hiện (ngày)',
        help='Thời gian đề xuất để hoàn thành dự án'
    )
    
    proposed_start_date = fields.Date(
        string='Ngày bắt đầu đề xuất'
    )
    
    proposed_end_date = fields.Date(
        string='Ngày hoàn thành đề xuất'
    )
    
    # ═══════════════════════════════════════════
    # ▶ TECHNICAL PROPOSAL
    # ═══════════════════════════════════════════
    
    technical_approach = fields.Html(
        string='Phương pháp kỹ thuật',
        help='Mô tả phương pháp và công nghệ sử dụng'
    )
    
    team_composition = fields.Html(
        string='Cơ cấu đội ngũ',
        help='Mô tả đội ngũ tham gia dự án'
    )
    
    quality_assurance = fields.Html(
        string='Đảm bảo chất lượng',
        help='Các biện pháp đảm bảo chất lượng'
    )
    
    risk_management = fields.Html(
        string='Quản lý rủi ro',
        help='Kế hoạch quản lý và giảm thiểu rủi ro'
    )
    
    # ═══════════════════════════════════════════
    # ▶ ATTACHMENTS & DOCUMENTS
    # ═══════════════════════════════════════════
    
    attachment_ids = fields.Many2many(
        'ir.attachment',
        'bid_attachment_rel',
        'bid_id',
        'attachment_id',
        string='Tài liệu đính kèm'
    )
    
    portfolio_attachments = fields.Many2many(
        'ir.attachment',
        'bid_portfolio_rel',
        'bid_id',
        'attachment_id',
        string='Portfolio/Hồ sơ dự án'
    )
    
    # ═══════════════════════════════════════════
    # ▶ EVALUATION
    # ═══════════════════════════════════════════
    
    evaluation_score = fields.Float(
        string='Điểm đánh giá',
        help='Điểm đánh giá tổng thể (0-100)'
    )
    
    evaluation_notes = fields.Html(
        string='Ghi chú đánh giá',
        help='Ghi chú từ quá trình đánh giá'
    )
    
    evaluator_id = fields.Many2one(
        'res.users',
        string='Người đánh giá'
    )
    
    evaluation_date = fields.Datetime(
        string='Ngày đánh giá'
    )
    
    # ═══════════════════════════════════════════
    # ▶ SUBMISSION TRACKING
    # ═══════════════════════════════════════════
    
    submitted_date = fields.Datetime(
        string='Ngày nộp hồ sơ'
    )
    
    last_modified_date = fields.Datetime(
        string='Ngày sửa đổi cuối',
        default=fields.Datetime.now
    )
    
    # ═══════════════════════════════════════════
    # ▶ COMPUTED FIELDS
    # ═══════════════════════════════════════════
    
    is_invited = fields.Boolean(
        string='Được mời',
        compute='_compute_is_invited',
        store=True
    )
    
    budget_variance = fields.Monetary(
        string='Chênh lệch ngân sách',
        compute='_compute_budget_variance',
        currency_field='currency_id'
    )
    
    # ═══════════════════════════════════════════
    # ▶ COMPUTE METHODS
    # ═══════════════════════════════════════════
    
    @api.depends('requirement_id', 'capacity_profile_id')
    def _compute_title(self):
        for record in self:
            if record.requirement_id and record.bidder_contractor_id:
                record.title = f"Dự thầu: {record.requirement_id.title} - {record.bidder_contractor_id.name}"
            else:
                record.title = "Hồ sơ dự thầu"
    
    @api.depends('invitation_id')
    def _compute_is_invited(self):
        for record in self:
            record.is_invited = bool(record.invitation_id)
    
    @api.depends('proposed_budget', 'requirement_id.budget_max')
    def _compute_budget_variance(self):
        for record in self:
            if record.proposed_budget and record.requirement_id.budget_max:
                record.budget_variance = record.proposed_budget - record.requirement_id.budget_max
            else:
                record.budget_variance = 0
    
    # ═══════════════════════════════════════════
    # ▶ VALIDATION
    # ═══════════════════════════════════════════
    
    @api.constrains('proposed_start_date', 'proposed_end_date')
    def _check_proposed_dates(self):
        for record in self:
            if record.proposed_start_date and record.proposed_end_date:
                if record.proposed_start_date >= record.proposed_end_date:
                    raise ValidationError(_("Ngày kết thúc đề xuất phải sau ngày bắt đầu"))
    
    # ═══════════════════════════════════════════
    # ▶ ACTIONS
    # ═══════════════════════════════════════════
    
    def action_submit(self):
        """Nộp hồ sơ dự thầu"""
        self.ensure_one()
        
        if self.state != 'draft':
            raise ValidationError(_("Chỉ có thể nộp hồ sơ ở trạng thái nháp"))
        
        self.state = 'submitted'
        self.submitted_date = fields.Datetime.now()
        
        # Cập nhật trạng thái requirement
        if self.requirement_id.state == 'matching':
            self.requirement_id.state = 'bidding'
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'message': 'Hồ sơ dự thầu đã được nộp thành công!',
                'type': 'success',
            }
        }
    
    def action_withdraw(self):
        """Rút lui hồ sơ dự thầu"""
        if self.state not in ['submitted', 'under_review']:
            raise ValidationError(_("Không thể rút lui hồ sơ ở trạng thái hiện tại"))
        
        self.state = 'withdrawn'
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'message': 'Đã rút lui hồ sơ dự thầu!',
                'type': 'info',
            }
        }
    
    def action_evaluate(self):
        """Mở wizard đánh giá hồ sơ"""
        return {
            'name': _('Đánh giá hồ sơ dự thầu'),
            'type': 'ir.actions.act_window',
            'res_model': 'vnfield.market.bid.evaluation.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_bid_id': self.id}
        }
    
    def action_award(self):
        """Trao thầu cho hồ sơ này"""
        self.ensure_one()
        
        if self.state not in ['submitted', 'under_review', 'shortlisted']:
            raise ValidationError(_("Không thể trao thầu cho hồ sơ ở trạng thái hiện tại"))
        
        # Đánh dấu hồ sơ này trúng thầu
        self.state = 'awarded'
        
        # Từ chối các hồ sơ khác của cùng requirement
        other_bids = self.requirement_id.bid_ids.filtered(lambda b: b.id != self.id and b.state in ['submitted', 'under_review', 'shortlisted'])
        other_bids.write({'state': 'rejected'})
        
        # Cập nhật trạng thái requirement
        self.requirement_id.state = 'awarded'
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'message': f'Đã trao thầu cho {self.bidder_contractor_id.name}!',
                'type': 'success',
            }
        }
