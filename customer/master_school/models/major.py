from odoo import models, fields
from odoo.exceptions import AccessError


class Major(models.Model):
    _name = 'x.major'
    _description = 'Ngành học'
    _rec_name = 'name'

    name = fields.Char(
        string='Tên ngành',
        required=True
    )

    code = fields.Char(
        string='Mã ngành',
        required=True
    )

    max_year = fields.Integer(
        string='Số năm học tối đa',
        required=True,
        help="VD: IT = 6, Y Dược = 8"
    )

    active = fields.Boolean(
        default=True
    )

    _sql_constraints = [
        ('code_unique', 'unique(code)', 'Mã ngành đã tồn tại!')
    ]

    def unlink(self):
        if not self.env.user.has_group('base.group_system'):
            raise AccessError("Chỉ admin mới được xóa ngành.")
        return super().unlink()
