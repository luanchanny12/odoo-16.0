from odoo import models, fields, api

class SchoolYear(models.Model):
    _name = 'x.school.year'
    _description = 'Niên khóa'
    _order = 'start_year desc'

    major_id = fields.Many2one(
        'x.major',
        string='Ngành học',
        required=True
    )

    start_year = fields.Integer(
        string='Năm bắt đầu',
        required=True
    )

    duration = fields.Integer(
        string='Thời gian học (năm)',
        compute='_compute_duration',
        store=True
    )

    end_year = fields.Integer(
        string='Năm kết thúc',
        compute='_compute_end_year',
        store=True
    )

    name = fields.Char(
        string='Niên khóa',
        compute='_compute_name',
        store=True
    )

    active = fields.Boolean(default=True)

    @api.depends('major_id.max_year')
    def _compute_duration(self):
        for rec in self:
            rec.duration = rec.major_id.max_year if rec.major_id else 0

    @api.depends('start_year', 'duration')
    def _compute_end_year(self):
        for rec in self:
            rec.end_year = rec.start_year + rec.duration

    @api.depends('start_year', 'end_year')
    def _compute_name(self):
        for rec in self:
            if rec.start_year and rec.end_year:
                rec.name = f"{rec.start_year} - {rec.end_year}"
