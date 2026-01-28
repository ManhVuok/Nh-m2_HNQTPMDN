from odoo import models, fields, api
from datetime import date

class QuanLyChamCongNgay(models.Model):
    _name = 'quan_ly_cham_cong_ngay'
    _description = 'Quản lý chấm công theo ngày'
    _rec_name = 'ngay_cham_cong'

    ngay_cham_cong = fields.Date(string="Ngày chấm công", required=True, default=fields.Date.today)
    cham_cong_ids = fields.One2many('bang_cham_cong', 'quan_ly_cham_cong_ngay_id', string="Danh sách chấm công")
    
    _sql_constraints = [
        ('ngay_cham_cong_uniq', 'unique (ngay_cham_cong)', 'Ngày này đã được tạo bảng chấm công!'),
    ]

    def action_load_employees(self):
        for record in self:
            # 1. Get all employees
            employees = self.env['nhan_vien'].search([])
            
            cham_cong_list = []
            for emp in employees:
                # 2. Check if BCC exists
                existing_bcc = self.env['bang_cham_cong'].search([
                    ('nhan_vien_id', '=', emp.id),
                    ('ngay_cham_cong', '=', record.ngay_cham_cong)
                ], limit=1)
                
                if existing_bcc:
                    # Link existing
                    # We write directly to avoid re-triggering unnecessary logic, or use simple link
                    if existing_bcc.quan_ly_cham_cong_ngay_id != record:
                         existing_bcc.write({'quan_ly_cham_cong_ngay_id': record.id})
                else:
                    # Create new, explicitly setting quan_ly_cham_cong_ngay_id
                    # Use default 'Ca lam' = 'Cả ngày' from our previous improvement
                    new_bcc = self.env['bang_cham_cong'].create({
                        'nhan_vien_id': emp.id,
                        'ngay_cham_cong': record.ngay_cham_cong,
                        'quan_ly_cham_cong_ngay_id': record.id,
                        'ca_lam': 'Cả ngày' 
                    })
