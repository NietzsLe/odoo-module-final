# -*- coding: utf-8 -*-
from odoo import models, fields, api, _

class VnfieldSkill(models.Model):
    """
    🎯 MODEL: Kỹ năng chuyên môn
    - Được sử dụng để matching giữa requirement và capacity profile
    """
    _name = 'vnfield.skill'
    _description = 'Skill - Kỹ năng chuyên môn'
    _order = 'category, name'
    _rec_name = 'name'

    name = fields.Char(
        string='Tên kỹ năng',
        required=True,
        help='Tên của kỹ năng chuyên môn'
    )
    
    description = fields.Text(
        string='Mô tả',
        help='Mô tả chi tiết về kỹ năng'
    )
    
    category = fields.Selection([
        ('construction', 'Thi công'),
        ('design', 'Thiết kế'),
        ('management', 'Quản lý'),
        ('technical', 'Kỹ thuật'),
        ('safety', 'An toàn lao động'),
        ('quality', 'Kiểm tra chất lượng'),
        ('other', 'Khác')
    ], string='Danh mục', required=True)
    
    active = fields.Boolean(
        string='Hoạt động',
        default=True
    )
    
    # Thống kê sử dụng
    requirement_count = fields.Integer(
        string='Số yêu cầu',
        compute='_compute_usage_stats'
    )
    
    capacity_count = fields.Integer(
        string='Số hồ sơ năng lực',
        compute='_compute_usage_stats'
    )
    
    def _compute_usage_stats(self):
        for record in self:
            record.requirement_count = self.env['vnfield.market.requirement'].search_count([
                ('skill_requirements', 'in', record.id)
            ])
            record.capacity_count = self.env['vnfield.market.capacity.profile'].search_count([
                ('skill_ids', 'in', record.id)
            ])
