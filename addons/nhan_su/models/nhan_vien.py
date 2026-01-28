from odoo import models, fields, api
from datetime import datetime
from odoo.exceptions import ValidationError

class NhanVien(models.Model):
    _name = 'nhan_vien'
    _description = 'Bảng chứa thông tin nhân viên'
    _rec_name = 'ho_va_ten'
    _order = 'ten asc, tuoi desc'

    ma_dinh_danh = fields.Char("Mã định danh", required=True)
    ho_ten_dem = fields.Char("Họ tên đệm", required=True)
    ten = fields.Char("Tên", required=True)
    ho_va_ten = fields.Char("Họ và tên", compute="_compute_ho_va_ten", store=True)
    ngay_sinh = fields.Date("Ngày sinh", required=True)
    tuoi = fields.Integer("Tuổi", compute="_compute_tinh_tuoi", store=True)
    gioi_tinh = fields.Selection(
        [
            ("Nam", "Nam"),
            ("Nữ", "Nữ")
        ],
        string="Giới tính",
        required=True,
    )
    que_quan = fields.Char("Quê quán", required=True)
    email = fields.Char("Email", required=True)
    so_dien_thoai = fields.Char("Số điện thoại", required=True)
    telegram_chat_id = fields.Char("Telegram Chat ID", help="ID chat để gửi thông báo lương")
    anh = fields.Binary("Ảnh")
    phong_ban_id = fields.Many2one("phong_ban", string="Phòng ban", compute="_compute_cong_tac", store=True)
    chuc_vu_id = fields.Many2one("chuc_vu", string="Chức vụ", compute="_compute_cong_tac", store=True)
    muc_luong_co_ban = fields.Float("Mức lương cơ bản", default=5000000)
    
    lich_su_cong_tac_ids = fields.One2many(
        "lich_su_cong_tac", 
        inverse_name="nhan_vien_id", 
        string="Danh sách lịch sử công tác"
    )
    danh_sach_chung_chi_bang_cap_ids = fields.One2many(
        "danh_sach_chung_chi_bang_cap",
        inverse_name="nhan_vien_id",
        string="Danh sách chứng chỉ bằng cấp"
    )
    
    @api.depends("ngay_sinh")
    def _compute_tinh_tuoi(self): 
        for record in self:
            if record.ngay_sinh:  # Kiểm tra nếu trường ngay_sinh tồn tại
                year_now = datetime.now().year  
                record.tuoi = year_now - record.ngay_sinh.year 
    
    @api.depends('ho_ten_dem', 'ten')
    def _compute_ho_va_ten(self):
        for record in self:
            record.ho_va_ten = (record.ho_ten_dem or '') + ' ' + (record.ten or '')
            
    @api.constrains("tuoi")
    def _check_tuoi(self):
        for record in self: # self là tập hợp tất cả bản ghi, record là bản ghi hiện tại
            if record.tuoi < 18:
                raise ValidationError("Tuổi không được nhỏ hơn 18")
    
    _sql_constraints = [
        ('ma_dinh_danh_uniq', 'unique (ma_dinh_danh)', 'Mã định danh nhân viên phải là duy nhất!'),
        ('email_uniq', 'unique (email)', 'Email nhân viên đã tồn tại!'),
    ]
    
    @api.depends("lich_su_cong_tac_ids.trang_thai", "lich_su_cong_tac_ids.loai_chuc_vu")
    def _compute_cong_tac(self):
        # Optimization: Fetch all related records in batch if possible, 
        # but for One2many inverse, iterating is often acceptable if pre-fetched.
        # However, we can optimize by avoiding the search if we trust the One2many relation.
        for record in self:
            # Filter in Python memory instead of DB query to avoid N+1 if data is pre-fetched
            current_job = next(
                (ls for ls in record.lich_su_cong_tac_ids 
                 if ls.loai_chuc_vu == 'Chính' and ls.trang_thai == 'Đang giữ'), 
                None
            )
            record.chuc_vu_id = current_job.chuc_vu_id.id if current_job else False
            record.phong_ban_id = current_job.phong_ban_id.id if current_job else False
