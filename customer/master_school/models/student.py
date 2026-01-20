from odoo import models, fields, api
from datetime import date
from odoo.exceptions import AccessError, ValidationError


class Student(models.Model):
    _name = 'x.student'
    _description = 'Sinh viên'
    _rec_name = 'name'

    # =====================
    # BASIC INFO
    # =====================
    name = fields.Char(
        string='Tên sinh viên',
        required=True
    )

    student_code = fields.Char(
        string='Mã sinh viên',
        required=True,
        copy=False,
        index=True
    )

    birth_date = fields.Date(
        string='Ngày sinh'
    )

    gender = fields.Selection(
        [
            ('male', 'Nam'),
            ('female', 'Nữ'),
            ('other', 'Khác')
        ],
        string='Giới tính',
        default='other'
    )

    email = fields.Char(
        string='Email',
        required=True
    )

    phone = fields.Char(
        string='Số điện thoại'
    )

    # TASK SAU: chuyển sang model major
    major_id = fields.Many2one(
        'x.major',
        string='Ngành học',
        required=True
    )

    # =====================
    # STATUS
    # =====================
    state = fields.Selection(
        [
            ('studying', 'Đang học'),
            ('paused', 'Tạm nghỉ'),
            ('graduated', 'Tốt nghiệp'),
            ('dropped', 'Bỏ học')
        ],
        string='Trạng thái',
        default='studying',
        tracking=True
        # tracking này là sau để làm log xem ai thay đôiỉ trạng thái
    )

    school_year_id = fields.Many2one(
        'x.school.year',
        string='Niên khóa',
        required=True,
        ondelete='restrict',
        domain="[('active','=',True), ('major_id','=',major_id)]"
    )

    # =====================
    # SYSTEM
    # =====================
    age = fields.Integer(
        string='Tuổi',
        compute='_compute_age',
        store=True
    )

    user_id = fields.Many2one(
        'res.users',
        string='Tài khoản đăng nhập',
        readonly=True,
        help="Tài khoản website của sinh viên (nếu có)"
    )

    # =====================
    # CONSTRAINTS
    # =====================
    _sql_constraints = [
        (
            'student_code_unique',
            'unique(student_code)',
            'Mã sinh viên đã tồn tại!'
        ),
        (
            'email_unique',
            'unique(email)',
            'Email đã tồn tại!'
        )
    ]

    # =====================
    # COMPUTE
    # =====================
    @api.depends('birth_date')
    def _compute_age(self):
        for rec in self:
            if rec.birth_date:
                today = date.today()
                rec.age = today.year - rec.birth_date.year - (
                    (today.month, today.day) <
                    (rec.birth_date.month, rec.birth_date.day)
                )
            else:
                rec.age = 0

    # =====================
    # BUSINESS ACTIONS
    # =====================
    def action_pause(self):
        """
        Chỉ ADMIN mới được cho sinh viên tạm nghỉ
        """
        if not self.env.user.has_group('base.group_system'):
            raise AccessError("Bạn không có quyền thực hiện thao tác này.")

        for rec in self:
            rec.state = 'paused'

    def action_create_website_user(self):
        if not self.env.user.has_group('base.group_system'):
            raise AccessError("Chỉ quản trị viên mới được tạo tài khoản sinh viên.")

        User = self.env['res.users'].sudo()

        portal_group = self.env.ref('base.group_portal')
        student_group = self.env.ref('master_school.group_student')

        for student in self:
            if student.user_id:
                continue

            user = User.create({
                'name': student.name,
                'login': student.email,
                'password': student.student_code,
                'groups_id': [(6, 0, [
                    portal_group.id,  # ⭐ BẮT BUỘC
                    student_group.id
                ])],
            })

            student.user_id = user.id

    def action_remove_website_user(self):
        """
        ADMIN xóa tài khoản website của sinh viên
        - Xóa res.users
        - Reset email, student_code để tránh trùng
        """
        if not self.env.user.has_group('base.group_system'):
            raise AccessError("Chỉ quản trị viên mới được xóa tài khoản sinh viên.")

        for student in self:
            if not student.user_id:
                continue

            # 1️⃣ XÓA USER WEBSITE
            student.user_id.sudo().unlink()

            # 2️⃣ RESET DỮ LIỆU NHẠY CẢM
            student.write({
                'user_id': False,
                'email': f"deleted_{student.id}@example.com",
                'student_code': f"DELETED_{student.id}",
            })

    def action_check_overdue(self):
        """
        Sinh viên quá hạn theo niên khóa
        """
        current_year = date.today().year

        for rec in self:
            if rec.state != 'studying':
                continue

            if rec.school_year_id.end_year < current_year:
                rec.state = 'dropped'

    def action_graduate(self):
        """
        Admin xác nhận sinh viên tốt nghiệp
        """
        if not self.env.user.has_group('base.group_system'):
            raise AccessError("Chỉ quản trị viên mới được xác nhận tốt nghiệp.")

        for rec in self:
            if rec.state != 'studying':
                continue
            rec.state = 'graduated'
