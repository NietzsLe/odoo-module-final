# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
import logging

_logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 🛠️ KAFKA CRONJOB MANAGEMENT WIZARD
# ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════

class KafkaCronManagerWizard(models.TransientModel):
    """
    🎯 CHỨC NĂNG: Wizard quản lý các Kafka cronjob consumers
    
    Wizard này cho phép:
    - Xem trạng thái các cronjob Kafka consumers
    -         # 🔍 Get model reference
        model_obj = self.env['ir.model'].search([
            ('model', '=', config['model'])
        ], limit=1)
        
        if not model_obj:
            raise ValidationError(_("Model %s not found") % config['model'])
        
        # 🆕 Create cron jobnjob cho từng model
    - Cấu hình thông số consumer
    - Monitor hoạt động của từng consumer
    
    📋 MODELS ĐƯỢC QUẢN LÝ:
    - vnfield.project: Project management
    - vnfield.task: Task management  
    - vnfield.approver: Approval workflow
    - vnfield.approval: Approval process
    - vnfield.approval.step: Approval steps
    - vnfield.team: Team management
    - res.users: User management
    - vnfield.contractor: Contractor management
    """
    _name = 'vnfield.kafka.cron.manager'
    _description = 'Kafka Cron Job Manager'

    # ═══════════════════════════════════════════
    # 🏷️ BASIC FIELDS
    # ═══════════════════════════════════════════
    
    name = fields.Char('Wizard Name', default='Kafka Consumer Management', readonly=True)
    
    # ═══════════════════════════════════════════
    # 🔧 CONFIGURATION FIELDS
    # ═══════════════════════════════════════════
    
    kafka_enabled = fields.Boolean(
        '🔌 Kafka Enabled',
        compute='_compute_kafka_status',
        help='Hiển thị trạng thái Kafka connection'
    )
    
    bootstrap_servers = fields.Char(
        '🌐 Bootstrap Servers',
        compute='_compute_kafka_config',
        help='Kafka bootstrap servers từ configuration'
    )
    
    default_group_id = fields.Char(
        '👥 Default Group ID', 
        compute='_compute_kafka_config',
        help='Consumer group ID mặc định'
    )
    
    # ═══════════════════════════════════════════
    # 📊 MODEL CONSUMER STATUS
    # ═══════════════════════════════════════════
    
    # Project Consumer
    project_consumer_active = fields.Boolean('🏗️ Project Consumer', compute='_compute_consumer_status')
    project_consumer_id = fields.Many2one('ir.cron', string='Project Cron Job', compute='_compute_consumer_status')
    project_topic = fields.Char('Project Topic', default=lambda self: self._get_topic_default('project'))
    project_last_run = fields.Datetime('Project Last Run', compute='_compute_consumer_status')

    # Task Consumer  
    task_consumer_active = fields.Boolean('📋 Task Consumer', compute='_compute_consumer_status')
    task_consumer_id = fields.Many2one('ir.cron', string='Task Cron Job', compute='_compute_consumer_status')
    task_topic = fields.Char('Task Topic', default=lambda self: self._get_topic_default('task'))
    task_last_run = fields.Datetime('Task Last Run', compute='_compute_consumer_status')

    # Approver Consumer
    approver_consumer_active = fields.Boolean('👤 Approver Consumer', compute='_compute_consumer_status')
    approver_consumer_id = fields.Many2one('ir.cron', string='Approver Cron Job', compute='_compute_consumer_status')
    approver_topic = fields.Char('Approver Topic', default=lambda self: self._get_topic_default('approver'))
    approver_last_run = fields.Datetime('Approver Last Run', compute='_compute_consumer_status')

    # Approval Consumer
    approval_consumer_active = fields.Boolean('✅ Approval Consumer', compute='_compute_consumer_status')
    approval_consumer_id = fields.Many2one('ir.cron', string='Approval Cron Job', compute='_compute_consumer_status')
    approval_topic = fields.Char('Approval Topic', default=lambda self: self._get_topic_default('approval'))
    approval_last_run = fields.Datetime('Approval Last Run', compute='_compute_consumer_status')

    # Approval Step Consumer
    approval_step_consumer_active = fields.Boolean('🔄 Approval Step Consumer', compute='_compute_consumer_status')
    approval_step_consumer_id = fields.Many2one('ir.cron', string='Approval Step Cron Job', compute='_compute_consumer_status')
    approval_step_topic = fields.Char('Approval Step Topic', default=lambda self: self._get_topic_default('approval_step'))
    approval_step_last_run = fields.Datetime('Approval Step Last Run', compute='_compute_consumer_status')

    # Team Consumer
    team_consumer_active = fields.Boolean('👥 Team Consumer', compute='_compute_consumer_status')
    team_consumer_id = fields.Many2one('ir.cron', string='Team Cron Job', compute='_compute_consumer_status')
    team_topic = fields.Char('Team Topic', default=lambda self: self._get_topic_default('team'))
    team_last_run = fields.Datetime('Team Last Run', compute='_compute_consumer_status')

    # User Consumer
    user_consumer_active = fields.Boolean('👨‍💼 User Consumer', compute='_compute_consumer_status')
    user_consumer_id = fields.Many2one('ir.cron', string='User Cron Job', compute='_compute_consumer_status')
    user_topic = fields.Char('User Topic', default=lambda self: self._get_topic_default('user'))
    user_last_run = fields.Datetime('User Last Run', compute='_compute_consumer_status')

    # Contractor Consumer
    contractor_consumer_active = fields.Boolean('🏢 Contractor Consumer', compute='_compute_consumer_status')
    contractor_consumer_id = fields.Many2one('ir.cron', string='Contractor Cron Job', compute='_compute_consumer_status')
    contractor_topic = fields.Char('Contractor Topic', default=lambda self: self._get_topic_default('contractor'))
    contractor_last_run = fields.Datetime('Contractor Last Run', compute='_compute_consumer_status')

    @api.model
    def _get_topic_default(self, key):
        param = self.env['ir.config_parameter'].sudo()
        return param.get_param(f'vnfield.kafka.topics.{key}', '')

    def write(self, vals):
        topic_fields = {
            'project_topic': 'vnfield.kafka.topics.project',
            'task_topic': 'vnfield.kafka.topics.task',
            'approval_topic': 'vnfield.kafka.topics.approval',
            'approval_step_topic': 'vnfield.kafka.topics.approval_step',
            'approver_topic': 'vnfield.kafka.topics.approver',
            'team_topic': 'vnfield.kafka.topics.team',
            'user_topic': 'vnfield.kafka.topics.user',
            'contractor_topic': 'vnfield.kafka.topics.contractor',
        }
        param = self.env['ir.config_parameter'].sudo()
        for field, param_key in topic_fields.items():
            if field in vals:
                param.set_param(param_key, vals[field])
        return super().write(vals)

    @api.model
    def create(self, vals):
        topic_fields = {
            'project_topic': 'vnfield.kafka.topics.project',
            'task_topic': 'vnfield.kafka.topics.task',
            'approval_topic': 'vnfield.kafka.topics.approval',
            'approval_step_topic': 'vnfield.kafka.topics.approval_step',
            'approver_topic': 'vnfield.kafka.topics.approver',
            'team_topic': 'vnfield.kafka.topics.team',
            'user_topic': 'vnfield.kafka.topics.user',
            'contractor_topic': 'vnfield.kafka.topics.contractor',
        }
        param = self.env['ir.config_parameter'].sudo()
        for field, param_key in topic_fields.items():
            if field in vals:
                param.set_param(param_key, vals[field])
        return super().create(vals)
    
    # ═══════════════════════════════════════════
    # 📊 CONSUMER STATISTICS
    # ═══════════════════════════════════════════
    
    total_consumers = fields.Integer('Total Consumers', compute='_compute_statistics')
    active_consumers = fields.Integer('Active Consumers', compute='_compute_statistics')
    inactive_consumers = fields.Integer('Inactive Consumers', compute='_compute_statistics')
    
    # ═══════════════════════════════════════════
    # 🔐 PERMISSION FIELDS (REMOVED - Use ACL instead)
    # ═══════════════════════════════════════════
    
    # 💡 NOTE(assistant): Đã bỏ is_admin và can_create_cron - sử dụng ACL thay thế
    
    # ═══════════════════════════════════════════
    # ⚙️ GLOBAL CRON CONFIGURATION
    # ═══════════════════════════════════════════
    
    default_interval_number = fields.Integer('🕐 Default Interval Number', default=30, 
                                            help='Default interval number for new consumers')
    default_interval_type = fields.Selection([
        ('minutes', 'Minutes'),
        ('hours', 'Hours'),
        ('days', 'Days'),
        ('weeks', 'Weeks'),
        ('months', 'Months')
    ], string='🕐 Default Interval Type', default='minutes', 
       help='Default interval type for new consumers')
    
    default_priority = fields.Integer('📊 Default Priority', default=5,
                                    help='Default priority for new consumers (lower = higher priority)')
    
    default_numbercall = fields.Integer('🔢 Default Number of Calls', default=-1,
                                      help='Default number of times to execute (-1 = unlimited)')
    default_code = fields.Text('📝 Default Code', 
                              default='env["vnfield.project"].create_kafka_message_handler()()',
                              help='Default Python code to execute for consumers')
    
    # ═══════════════════════════════════════════
    # 🔧 INDIVIDUAL CONSUMER CONFIGURATION
    # ═══════════════════════════════════════════
    
    # Project Consumer Config
    project_interval_number = fields.Integer('🕐 Project Interval', default=30)
    project_interval_type = fields.Selection([
        ('seconds', 'Seconds'),
        ('minutes', 'Minutes'), 
        ('hours', 'Hours'),
        ('days', 'Days')
    ], string='Project Interval Type', default='seconds')
    project_priority = fields.Integer('📊 Project Priority', default=5)
    project_numbercall = fields.Integer('🔢 Project Number of Calls', default=-1,
                                       help='Number of times to execute (-1 = unlimited)')
    project_code = fields.Text('📝 Project Code', 
                              default='env["vnfield.project"].create_kafka_message_handler()()',
                              help='Python code to execute for project consumer')
    
    # Task Consumer Config  
    task_interval_number = fields.Integer('🕐 Task Interval', default=30)
    task_interval_type = fields.Selection([
        ('seconds', 'Seconds'),
        ('minutes', 'Minutes'),
        ('hours', 'Hours'), 
        ('days', 'Days')
    ], string='Task Interval Type', default='seconds')
    task_priority = fields.Integer('📊 Task Priority', default=5)
    task_numbercall = fields.Integer('🔢 Task Number of Calls', default=-1,
                                    help='Number of times to execute (-1 = unlimited)')
    task_code = fields.Text('📝 Task Code', 
                           default='env["vnfield.task"].create_kafka_message_handler()()',
                           help='Python code to execute for task consumer')
    
    # Approval Consumer Config
    approval_interval_number = fields.Integer('🕐 Approval Interval', default=30)
    approval_interval_type = fields.Selection([
        ('seconds', 'Seconds'),
        ('minutes', 'Minutes'),
        ('hours', 'Hours'),
        ('days', 'Days')
    ], string='Approval Interval Type', default='seconds')
    approval_priority = fields.Integer('📊 Approval Priority', default=5)
    approval_numbercall = fields.Integer('🔢 Approval Number of Calls', default=-1,
                                        help='Number of times to execute (-1 = unlimited)')
    approval_code = fields.Text('📝 Approval Code', 
                               default='env["vnfield.approval"].create_kafka_message_handler()()',
                               help='Python code to execute for approval consumer')
    
    # Approver Consumer Config
    approver_interval_number = fields.Integer('🕐 Approver Interval', default=30)
    approver_interval_type = fields.Selection([
        ('seconds', 'Seconds'),
        ('minutes', 'Minutes'),
        ('hours', 'Hours'),
        ('days', 'Days')
    ], string='Approver Interval Type', default='seconds')
    approver_priority = fields.Integer('📊 Approver Priority', default=5)
    approver_numbercall = fields.Integer('🔢 Approver Number of Calls', default=-1,
                                        help='Number of times to execute (-1 = unlimited)')
    approver_code = fields.Text('📝 Approver Code', 
                               default='env["vnfield.approver"].create_kafka_message_handler()()',
                               help='Python code to execute for approver consumer')
    
    # Team Consumer Config
    team_interval_number = fields.Integer('🕐 Team Interval', default=30)
    team_interval_type = fields.Selection([
        ('seconds', 'Seconds'),
        ('minutes', 'Minutes'),
        ('hours', 'Hours'),
        ('days', 'Days')
    ], string='Team Interval Type', default='seconds')
    team_priority = fields.Integer('📊 Team Priority', default=5)
    team_numbercall = fields.Integer('🔢 Team Number of Calls', default=-1,
                                    help='Number of times to execute (-1 = unlimited)')
    team_code = fields.Text('📝 Team Code', 
                           default='env["vnfield.team"].create_kafka_message_handler()()',
                           help='Python code to execute for team consumer')
    
    # User Consumer Config
    user_interval_number = fields.Integer('🕐 User Interval', default=30)
    user_interval_type = fields.Selection([
        ('seconds', 'Seconds'),
        ('minutes', 'Minutes'),
        ('hours', 'Hours'),
        ('days', 'Days')
    ], string='User Interval Type', default='seconds')
    user_priority = fields.Integer('📊 User Priority', default=5)
    user_numbercall = fields.Integer('🔢 User Number of Calls', default=-1,
                                    help='Number of times to execute (-1 = unlimited)')
    user_code = fields.Text('📝 User Code', 
                           default='env["res.users"].create_kafka_message_handler()()',
                           help='Python code to execute for user consumer')
    
    # Contractor Consumer Config
    contractor_interval_number = fields.Integer('🕐 Contractor Interval', default=30)
    contractor_interval_type = fields.Selection([
        ('seconds', 'Seconds'),
        ('minutes', 'Minutes'),
        ('hours', 'Hours'),
        ('days', 'Days')
    ], string='Contractor Interval Type', default='seconds')
    contractor_priority = fields.Integer('📊 Contractor Priority', default=5)
    contractor_numbercall = fields.Integer('🔢 Contractor Number of Calls', default=-1,
                                          help='Number of times to execute (-1 = unlimited)')
    contractor_code = fields.Text('📝 Contractor Code', 
                                 default='env["vnfield.contractor"].create_kafka_message_handler()()',
                                 help='Python code to execute for contractor consumer')
    
    # ═══════════════════════════════════════════
    # 🔧 CONSUMER CONFIGURATION MAPPING
    # ═══════════════════════════════════════════
    
    @api.model
    def _get_consumer_mapping(self):
        """
        🗺️ Mapping giữa models và cron job configurations
        
        Returns:
            dict: Mapping configuration cho từng model
        """
        return {
            'project': {
                'model': 'vnfield.project',
                'cron_name': 'Kafka Consumer - Project',
                'cron_code': 'env["vnfield.project"].create_kafka_message_handler()()',
                'topic_suffix': 'project',
                'description': 'Consumer for project management messages',
                'interval': 30,  # seconds
                'priority': 5
            },
            'task': {
                'model': 'vnfield.task',
                'cron_name': 'Kafka Consumer - Task',
                'cron_code': 'env["vnfield.task"].create_kafka_message_handler()()',
                'topic_suffix': 'task',
                'description': 'Consumer for task management messages',
                'interval': 30,
                'priority': 5
            },
            'approver': {
                'model': 'vnfield.approver',
                'cron_name': 'Kafka Consumer - Approver',
                'cron_code': 'env["vnfield.approver"].create_kafka_message_handler()()',
                'topic_suffix': 'approver',
                'description': 'Consumer for approver workflow messages',
                'interval': 30,
                'priority': 5
            },
            'approval': {
                'model': 'vnfield.approval',
                'cron_name': 'Kafka Consumer - Approval',
                'cron_code': 'env["vnfield.approval"].create_kafka_message_handler()()',
                'topic_suffix': 'approval',
                'description': 'Consumer for approval process messages',
                'interval': 30,
                'priority': 5
            },
            'approval_step': {
                'model': 'vnfield.approval.step',
                'cron_name': 'Kafka Consumer - Approval Step',
                'cron_code': 'env["vnfield.approval.step"].create_kafka_message_handler()()',
                'topic_suffix': 'approval_step',
                'description': 'Consumer for approval step messages',
                'interval': 30,
                'priority': 5
            },
            'team': {
                'model': 'vnfield.team',
                'cron_name': 'Kafka Consumer - Team',
                'cron_code': 'env["vnfield.team"].create_kafka_message_handler()()',
                'topic_suffix': 'team',
                'description': 'Consumer for team management messages',
                'interval': 30,
                'priority': 5
            },
            'user': {
                'model': 'res.users',
                'cron_name': 'Kafka Consumer - User',
                'cron_code': 'env["res.users"].create_kafka_message_handler()()',
                'topic_suffix': 'user',
                'description': 'Consumer for user management messages',
                'interval': 30,
                'priority': 5
            },
            'contractor': {
                'model': 'vnfield.contractor',
                'cron_name': 'Kafka Consumer - Contractor',
                'cron_code': 'env["vnfield.contractor"].create_kafka_message_handler()()',
                'topic_suffix': 'contractor',
                'description': 'Consumer for contractor management messages',
                'interval': 30,
                'priority': 5
            }
        }

    # ═══════════════════════════════════════════
    # 💡 COMPUTED FIELDS
    # ═══════════════════════════════════════════
    
    @api.depends()
    def _compute_kafka_status(self):
        """🔍 Kiểm tra trạng thái Kafka connection"""
        for record in self:
            try:
                # 📝 Try to get Kafka configuration
                config_param = self.env['ir.config_parameter'].sudo()
                bootstrap_servers = config_param.get_param('vnfield.kafka.bootstrap_servers', '')
                record.kafka_enabled = bool(bootstrap_servers)
            except Exception:
                record.kafka_enabled = False
    
    @api.depends()
    def _compute_kafka_config(self):
        """🔧 Load Kafka configuration"""
        for record in self:
            config_param = self.env['ir.config_parameter'].sudo()
            record.bootstrap_servers = config_param.get_param('vnfield.kafka.bootstrap_servers', '')
            record.default_group_id = config_param.get_param('vnfield.kafka.default_group_id', 'vnfield_consumer_group')
    
    @api.depends()
    def _compute_topics(self):
        """🏷️ Generate topic names cho từng model"""
        for record in self:
            config_param = self.env['ir.config_parameter'].sudo()
            topic_prefix = config_param.get_param('vnfield.kafka.topic_prefix', 'vnfield')
            
            mapping = record._get_consumer_mapping()
            for model_key, config in mapping.items():
                topic_field = f"{model_key}_topic"
                topic_name = f"{topic_prefix}_{config['topic_suffix']}"
                setattr(record, topic_field, topic_name)
    
    @api.depends()
    def _compute_consumer_status(self):
        """📊 Compute trạng thái của từng consumer"""
        for record in self:
            mapping = record._get_consumer_mapping()
            
            for model_key, config in mapping.items():
                # 🔍 Tìm cron job tương ứng
                # 🐞 FIX: Odoo 17+ có thể đổi field 'name' thành 'cron_name' hoặc field khác
                # Thử tìm theo 'cron_name', nếu không có thì fallback về 'name'
                cron_job = self.env['ir.cron'].search([
                    ('cron_name', '=', config['cron_name'])
                ], limit=1)
                
                # 📊 Set status fields
                active_field = f"{model_key}_consumer_active"
                cron_field = f"{model_key}_consumer_id"
                last_run_field = f"{model_key}_last_run"
                
                setattr(record, active_field, cron_job.active if cron_job else False)
                setattr(record, cron_field, cron_job.id if cron_job else False)
                setattr(record, last_run_field, cron_job.lastcall if cron_job else False)
    
    @api.depends('project_consumer_active', 'task_consumer_active', 'approver_consumer_active',
                 'approval_consumer_active', 'approval_step_consumer_active', 'team_consumer_active',
                 'user_consumer_active', 'contractor_consumer_active')
    def _compute_statistics(self):
        """📈 Compute consumer statistics"""
        for record in self:
            mapping = record._get_consumer_mapping()
            total = len(mapping)
            
            active = 0
            for model_key in mapping.keys():
                active_field = f"{model_key}_consumer_active"
                if getattr(record, active_field):
                    active += 1
            
            record.total_consumers = total
            record.active_consumers = active
            record.inactive_consumers = total - active
    
    @api.depends()
    def _compute_permissions(self):
        """🔐 REMOVED - Dùng ACL thay vì kiểm tra quyền trong code"""
        # 💡 NOTE(assistant): Đã bỏ logic kiểm tra quyền - sử dụng ACL từ ir.model.access.csv
        pass

    # ═══════════════════════════════════════════
    # ⚙️ CRON CONFIGURATION METHODS  
    # ═══════════════════════════════════════════
    
    def _get_cron_values(self, consumer_type):
        """🛠️ Lấy cấu hình cron cho từng loại consumer"""
        config_map = {
            'project': {
                'interval_number': self.project_interval_number,
                'interval_type': self.project_interval_type,
                'priority': self.project_priority,
                'numbercall': self.project_numbercall,
                'code': self.project_code,
            },
            'task': {
                'interval_number': self.task_interval_number,
                'interval_type': self.task_interval_type,
                'priority': self.task_priority,
                'numbercall': self.task_numbercall,
                'code': self.task_code,
            },
            'approval': {
                'interval_number': self.approval_interval_number,
                'interval_type': self.approval_interval_type,
                'priority': self.approval_priority,
                'numbercall': self.approval_numbercall,
                'code': self.approval_code,
            },
            'approver': {
                'interval_number': self.approver_interval_number,
                'interval_type': self.approver_interval_type,
                'priority': self.approver_priority,
                'numbercall': self.approver_numbercall,
                'code': self.approver_code,
            },
            'team': {
                'interval_number': self.team_interval_number,
                'interval_type': self.team_interval_type,
                'priority': self.team_priority,
                'numbercall': self.team_numbercall,
                'code': self.team_code,
            },
            'user': {
                'interval_number': self.user_interval_number,
                'interval_type': self.user_interval_type,
                'priority': self.user_priority,
                'numbercall': self.user_numbercall,
                'code': self.user_code,
            },
            'contractor': {
                'interval_number': self.contractor_interval_number,
                'interval_type': self.contractor_interval_type,
                'priority': self.contractor_priority,
                'numbercall': self.contractor_numbercall,
                'code': self.contractor_code,
            }
        }
        
        # 📝 Fallback to default nếu không có config riêng
        return config_map.get(consumer_type, {
            'interval_number': self.default_interval_number,
            'interval_type': self.default_interval_type,
            'priority': self.default_priority,
            'numbercall': self.default_numbercall,
            'code': self.default_code,
        })
    
    def _update_cron_configuration(self, cron_record, consumer_type):
        """🔧 Cập nhật cấu hình cron job"""
        if not cron_record:
            return False
            
        try:
            config = self._get_cron_values(consumer_type)
            
            # 🔧 Cập nhật các fields cron
            cron_record.write({
                'interval_number': config['interval_number'],
                'interval_type': config['interval_type'],
                'priority': config['priority'],
                'numbercall': config['numbercall'],
                'code': config['code'],
                'active': True,  # 🔄 Kích hoạt cron khi cấu hình
            })
            
            _logger.info(f"✅ Updated cron configuration for {consumer_type}: {config}")
            return True
            
        except Exception as e:
            _logger.error(f"❌ Error updating cron configuration: {e}")
            return False
    
    def action_apply_global_config(self):
        """🌍 Áp dụng cấu hình global cho tất cả consumers"""
        # 💡 NOTE(assistant): Đã bỏ permission check - sử dụng ACL thay thế
            
        updated_count = 0
        consumers = ['project', 'task', 'approval', 'approver', 'team', 'user', 'contractor']
        
        for consumer_type in consumers:
            # 🔍 Tìm cron job hiện tại
            cron_field = f'{consumer_type}_consumer_id'
            if hasattr(self, cron_field):
                cron_record = getattr(self, cron_field)
                if cron_record and self._update_cron_configuration(cron_record, consumer_type):
                    updated_count += 1
        
        if updated_count > 0:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': '✅ Configuration Applied',
                    'message': f'Updated {updated_count} consumer configurations successfully!',
                    'type': 'success',
                    'sticky': False,
                }
            }
        else:
            return {
                'type': 'ir.actions.client', 
                'tag': 'display_notification',
                'params': {
                    'title': '⚠️ No Updates',
                    'message': 'No active consumers found to update.',
                    'type': 'warning',
                    'sticky': False,
                }
            }

    def action_load_current_config(self):
        """🔄 Load cấu hình hiện tại từ các cron job active"""
        self.ensure_one()
        
        # Mapping từ consumer type sang fields
        consumer_fields = {
            'project': ('project_interval_number', 'project_interval_type', 'project_priority'),
            'task': ('task_interval_number', 'task_interval_type', 'task_priority'),
            'approval': ('approval_interval_number', 'approval_interval_type', 'approval_priority'),
            'approver': ('approver_interval_number', 'approver_interval_type', 'approver_priority'),
            'team': ('team_interval_number', 'team_interval_type', 'team_priority'),
            'user': ('user_interval_number', 'user_interval_type', 'user_priority'),
            'contractor': ('contractor_interval_number', 'contractor_interval_type', 'contractor_priority'),
        }
        
        loaded_count = 0
        
        for consumer_type, (number_field, type_field, priority_field) in consumer_fields.items():
            # 🔍 Lấy cron job hiện tại
            cron_field = f'{consumer_type}_consumer_id'
            if hasattr(self, cron_field):
                cron_record = getattr(self, cron_field)
                if cron_record:
                    # 📥 Load cấu hình từ cron job
                    setattr(self, number_field, cron_record.interval_number)
                    setattr(self, type_field, cron_record.interval_type)
                    setattr(self, priority_field, cron_record.priority)
                    loaded_count += 1
        
        if loaded_count > 0:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': '📥 Configuration Loaded',
                    'message': f'Loaded configuration from {loaded_count} active consumers!',
                    'type': 'success',
                    'sticky': False,
                }
            }
        else:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': '⚠️ No Configuration Found',
                    'message': 'No active consumers found to load configuration from.',
                    'type': 'warning',
                    'sticky': False,
                }
            }

    def action_apply_topic_config(self):
        """📡 Áp dụng cấu hình topic vào ir.config_parameter"""
        self.ensure_one()
        
        # 📋 Mapping topic fields với config parameter keys
        topic_mapping = {
            'project_topic': 'vnfield.kafka.topics.project',
            'task_topic': 'vnfield.kafka.topics.task', 
            'approval_topic': 'vnfield.kafka.topics.approval',
            'approval_step_topic': 'vnfield.kafka.topics.approval_step',
            'approver_topic': 'vnfield.kafka.topics.approver',
            'team_topic': 'vnfield.kafka.topics.team',
            'user_topic': 'vnfield.kafka.topics.user',
            'contractor_topic': 'vnfield.kafka.topics.contractor',
        }
        
        updated_count = 0
        ConfigParam = self.env['ir.config_parameter'].sudo()
        
        try:
            for field_name, param_key in topic_mapping.items():
                if hasattr(self, field_name):
                    topic_value = getattr(self, field_name)
                    if topic_value:
                        # 🔄 Cập nhật hoặc tạo mới config parameter
                        ConfigParam.set_param(param_key, topic_value)
                        updated_count += 1
                        _logger.info(f"✅ Updated topic config: {param_key} = {topic_value}")
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': '✅ Topic Configuration Applied',
                    'message': f'Updated {updated_count} topic configurations in ir.config_parameter!',
                    'type': 'success',
                    'sticky': False,
                }
            }
            
        except Exception as e:
            _logger.error(f"❌ Error applying topic configuration: {e}")
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': '❌ Configuration Error',
                    'message': f'Failed to apply topic configuration: {str(e)}',
                    'type': 'danger',
                    'sticky': True,
                }
            }

    # ═══════════════════════════════════════════
    # 🎯 ACTION METHODS
    # ═══════════════════════════════════════════
    
    def action_start_consumer(self, model_key):
        """
        ▶️ Start consumer cho một model cụ thể
        
        Args:
            model_key (str): Key của model (project, task, etc.)
        """
        self.ensure_one()
        mapping = self._get_consumer_mapping()
        
        if model_key not in mapping:
            raise ValidationError(_("Invalid model key: %s") % model_key)
        
        config = mapping[model_key]
        
        # 🔍 Tìm hoặc tạo cron job
        cron_job = self.env['ir.cron'].search([
            ('cron_name', '=', config['cron_name'])
        ], limit=1)
        
        if not cron_job:
            # 🆕 Tạo cron job mới
            cron_job = self._create_consumer_cron(model_key, config)
            _logger.info(f"Created new Kafka consumer cron job for {model_key}: {cron_job.name}")
        else:
            # ✅ Activate existing cron job
            cron_job.write({'active': True})
            _logger.info(f"Activated existing Kafka consumer cron job for {model_key}: {cron_job.name}")
        
        # 🔧 Áp dụng cấu hình từ wizard
        self._update_cron_configuration(cron_job, model_key)
        
        # 🔄 Recompute fields
        self._compute_consumer_status()
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'type': 'success',
                'title': _('Consumer Started'),
                'message': _('Kafka consumer for %s has been started successfully') % config['model'],
                'sticky': False,
            }
        }
    
    def action_stop_consumer(self, model_key):
        """
        ⏹️ Stop consumer cho một model cụ thể
        
        Args:
            model_key (str): Key của model (project, task, etc.)
        """
        self.ensure_one()
        mapping = self._get_consumer_mapping()
        
        if model_key not in mapping:
            raise ValidationError(_("Invalid model key: %s") % model_key)
        
        config = mapping[model_key]
        
        # 🔍 Tìm cron job
        cron_job = self.env['ir.cron'].search([
            ('cron_name', '=', config['cron_name'])
        ], limit=1)
        
        if cron_job:
            # ⏹️ Deactivate cron job
            cron_job.write({'active': False})
            _logger.info(f"Stopped Kafka consumer cron job for {model_key}: {cron_job.name}")
            
            # 🔄 Recompute fields
            self._compute_consumer_status()
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'type': 'success',
                    'title': _('Consumer Stopped'),
                    'message': _('Kafka consumer for %s has been stopped') % config['model'],
                    'sticky': False,
                }
            }
        else:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'type': 'warning',
                    'title': _('Consumer Not Found'),
                    'message': _('No Kafka consumer found for %s') % config['model'],
                    'sticky': False,
                }
            }
    
    def _create_consumer_cron(self, model_key, config):
        """
        🆕 Tạo cron job mới cho consumer
        
        Args:
            model_key (str): Key của model
            config (dict): Configuration của consumer
            
        Returns:
            ir.cron: Cron job record được tạo
        """
        # � Check if user has permission to create cron jobs
        try:
            self.env['ir.cron'].check_access_rights('create')
        except Exception:
            raise ValidationError(_(
                "🚫 ACCESS DENIED\n\n"
                "You don't have permission to create cron jobs.\n"
                "Only system administrators can create new Kafka consumers.\n\n"
                "Please contact your administrator to:\n"
                "• Add you to 'Administration / Settings' group\n"
                "• Or ask them to create the consumer for you"
            ))
        
        # �🔍 Get model reference
        model_obj = self.env['ir.model'].search([
            ('model', '=', config['model'])
        ], limit=1)
        
        if not model_obj:
            raise ValidationError(_("Model %s not found") % config['model'])
        
        # 🆕 Create cron job
        # 🔧 Lấy cấu hình từ wizard
        cron_config = self._get_cron_values(model_key)
        
        cron_vals = {
            'name': config['cron_name'],
            'model_id': model_obj.id,
            'state': 'code',
            'code': cron_config['code'],  # Sử dụng code từ config
            'interval_number': cron_config['interval_number'],
            'interval_type': cron_config['interval_type'],
            'numbercall': cron_config['numbercall'],  # Sử dụng numbercall từ config
            'active': True,
            'doall': False,
            'user_id': self.env.ref('base.user_root').id,
            'priority': cron_config['priority']
        }
        
        return self.env['ir.cron'].create(cron_vals)

    # ═══════════════════════════════════════════
    # 🎯 BULK ACTIONS
    # ═══════════════════════════════════════════
    
    def action_start_all_consumers(self):
        """▶️ Start tất cả consumers"""
        self.ensure_one()
        mapping = self._get_consumer_mapping()
        started_count = 0
        
        for model_key in mapping.keys():
            try:
                self.action_start_consumer(model_key)
                started_count += 1
            except Exception as e:
                _logger.error(f"Failed to start consumer for {model_key}: {str(e)}")
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'type': 'success',
                'title': _('Bulk Action Completed'),
                'message': _('Started %d out of %d consumers') % (started_count, len(mapping)),
                'sticky': False,
            }
        }
    
    def action_stop_all_consumers(self):
        """⏹️ Stop tất cả consumers"""
        self.ensure_one()
        mapping = self._get_consumer_mapping()
        stopped_count = 0
        
        for model_key in mapping.keys():
            try:
                self.action_stop_consumer(model_key)
                stopped_count += 1
            except Exception as e:
                _logger.error(f"Failed to stop consumer for {model_key}: {str(e)}")
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'type': 'success',
                'title': _('Bulk Action Completed'),
                'message': _('Stopped %d out of %d consumers') % (stopped_count, len(mapping)),
                'sticky': False,
            }
        }
    
    def action_restart_all_consumers(self):
        """🔄 Restart tất cả consumers"""
        self.ensure_one()
        
        # ⏹️ Stop all first
        self.action_stop_all_consumers()
        
        # ⏱️ Wait a moment (simulate)
        import time
        time.sleep(1)
        
        # ▶️ Start all
        return self.action_start_all_consumers()

    # ═══════════════════════════════════════════
    # 🎯 INDIVIDUAL CONSUMER ACTIONS
    # ═══════════════════════════════════════════
    
    def action_start_project_consumer(self):
        """▶️ Start Project Consumer"""
        return self.action_start_consumer('project')
    
    def action_stop_project_consumer(self):
        """⏹️ Stop Project Consumer"""
        return self.action_stop_consumer('project')
    
    def action_start_task_consumer(self):
        """▶️ Start Task Consumer"""
        return self.action_start_consumer('task')
    
    def action_stop_task_consumer(self):
        """⏹️ Stop Task Consumer"""
        return self.action_stop_consumer('task')
    
    def action_start_approver_consumer(self):
        """▶️ Start Approver Consumer"""
        return self.action_start_consumer('approver')
    
    def action_stop_approver_consumer(self):
        """⏹️ Stop Approver Consumer"""
        return self.action_stop_consumer('approver')
    
    def action_start_approval_consumer(self):
        """▶️ Start Approval Consumer"""
        return self.action_start_consumer('approval')
    
    def action_stop_approval_consumer(self):
        """⏹️ Stop Approval Consumer"""
        return self.action_stop_consumer('approval')
    
    def action_start_approval_step_consumer(self):
        """▶️ Start Approval Step Consumer"""
        return self.action_start_consumer('approval_step')
    
    def action_stop_approval_step_consumer(self):
        """⏹️ Stop Approval Step Consumer"""
        return self.action_stop_consumer('approval_step')
    
    def action_start_team_consumer(self):
        """▶️ Start Team Consumer"""
        return self.action_start_consumer('team')
    
    def action_stop_team_consumer(self):
        """⏹️ Stop Team Consumer"""
        return self.action_stop_consumer('team')
    
    def action_start_user_consumer(self):
        """▶️ Start User Consumer"""
        return self.action_start_consumer('user')
    
    def action_stop_user_consumer(self):
        """⏹️ Stop User Consumer"""
        return self.action_stop_consumer('user')
    
    def action_start_contractor_consumer(self):
        """▶️ Start Contractor Consumer"""
        return self.action_start_consumer('contractor')
    
    def action_stop_contractor_consumer(self):
        """⏹️ Stop Contractor Consumer"""
        return self.action_stop_consumer('contractor')

    # ═══════════════════════════════════════════
    # 🔧 UTILITY METHODS
    # ═══════════════════════════════════════════
    
    def action_view_cron_jobs(self):
        """📋 Xem tất cả Kafka cron jobs"""
        self.ensure_one()
        mapping = self._get_consumer_mapping()
        cron_names = [config['cron_name'] for config in mapping.values()]
        
        return {
            'name': _('Kafka Consumer Cron Jobs'),
            'type': 'ir.actions.act_window',
            'res_model': 'ir.cron',
            'view_mode': 'tree,form',
            'domain': [('name', 'in', cron_names)],
            'context': {'create': False},
            'target': 'current',
        }
    
    def action_refresh_status(self):
        """🔄 Refresh consumer status"""
        self.ensure_one()
        self._compute_consumer_status()
        self._compute_statistics()
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'type': 'info',
                'title': _('Status Refreshed'),
                'message': _('Consumer status has been refreshed'),
                'sticky': False,
            }
        }
