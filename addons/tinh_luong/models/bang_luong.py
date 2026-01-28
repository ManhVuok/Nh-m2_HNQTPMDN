# -*- coding: utf-8 -*-
from odoo import models, fields, api
from datetime import datetime
from odoo.exceptions import UserError
import requests
import logging

_logger = logging.getLogger(__name__)

class BangLuong(models.Model):
    _name = 'bang.luong'
    _description = 'Bảng Lương'
    _rec_name = 'name'

    name = fields.Char(string="Mã phiếu lương", compute="_compute_name", store=True)
    nhan_vien_id = fields.Many2one('nhan_vien', string="Nhân viên", required=True)
    thang_nam = fields.Date(string="Tháng/Năm", required=True, default=fields.Date.today)
    
    # Link to Attendance
    cham_cong_ids = fields.Many2many('bang_cham_cong', string="Dữ liệu chấm công", compute="_compute_cham_cong")
    
    # Salary Components
    luong_co_ban = fields.Float(string="Lương cơ bản", related="nhan_vien_id.muc_luong_co_ban", readonly=False, store=True)
    phu_cap = fields.Float(string="Phụ cấp", default=0)
    
    so_cong_chuan = fields.Float(string="Số công chuẩn", default=26.0, required=True)
    so_cong_thuc_te = fields.Float(string="Số công thực tế", compute="_compute_so_cong_thuc_te", store=True)

    @api.depends('cham_cong_ids', 'cham_cong_ids.ca_lam')
    def _compute_so_cong_thuc_te(self):
        for record in self:
            total_days = 0
            for cc in record.cham_cong_ids:
                if cc.trang_thai == 'vang_mat':
                    continue
                # Assuming simple logic: present = counts.
                if cc.ca_lam == 'Cả ngày':
                    total_days += 1
                elif cc.ca_lam in ['Sáng', 'Chiều']:
                    total_days += 0.5
            record.so_cong_thuc_te = total_days
    
    # Penalties (Calculated from Attendance)
    tong_phut_di_muon = fields.Float(string="Tổng phút đi muộn", compute="_compute_tong_phut", store=True)
    tong_phut_ve_som = fields.Float(string="Tổng phút về sớm", compute="_compute_tong_phut", store=True)
    tien_phat = fields.Float(string="Tiền phạt", compute="_compute_tien_phat", store=True)
    
    # Final
    thuc_linh = fields.Float(string="Thực lĩnh", compute="_compute_thuc_linh", store=True)
    
    state = fields.Selection([
        ('draft', 'Nháp'),
        ('confirmed', 'Đã xác nhận'),
        ('paid', 'Đã thanh toán')
    ], string="Trạng thái", default='draft')

    _sql_constraints = [
        ('nhan_vien_thang_uniq', 'unique (nhan_vien_id, thang_nam)', 'Mỗi nhân viên chỉ được có một bảng lương trong tháng!'),
    ]

    @api.depends('nhan_vien_id', 'thang_nam')
    def _compute_name(self):
        for record in self:
            if record.nhan_vien_id and record.thang_nam:
                record.name = f"Lương {record.nhan_vien_id.ho_va_ten} - {record.thang_nam.strftime('%m/%Y')}"
            else:
                record.name = "New"

    def _compute_cham_cong(self):
        # Optimization: Prepare domain to fetch all potentially relevant attendance records at once
        # However, since each record might have a different month, batching is tricky.
        # But we can optimize by grouping by month.
        
        for record in self:
            if not record.nhan_vien_id or not record.thang_nam:
                record.cham_cong_ids = False
                continue
                
            start_date = record.thang_nam.replace(day=1)
            end_date = start_date.replace(month=start_date.month+1) if start_date.month < 12 else start_date.replace(year=start_date.year+1, month=1)
            
            # Use direct domain on One2many/Many2many relation or search
            # Ideally this should be a search, but let's make sure it's efficient.
            record.cham_cong_ids = self.env['bang_cham_cong'].search([
                ('nhan_vien_id', '=', record.nhan_vien_id.id),
                ('ngay_cham_cong', '>=', start_date),
                ('ngay_cham_cong', '<', end_date)
            ])

    @api.depends('cham_cong_ids')
    def _compute_tong_phut(self):
        for record in self:
            di_muon = sum(cc.phut_di_muon for cc in record.cham_cong_ids)
            ve_som = sum(cc.phut_ve_som for cc in record.cham_cong_ids)
            record.tong_phut_di_muon = di_muon
            record.tong_phut_ve_som = ve_som

    @api.depends('tong_phut_di_muon', 'tong_phut_ve_som', 'luong_co_ban', 'so_cong_chuan')
    def _compute_tien_phat(self):
        for record in self:
            # Rate per minute = luong_co_ban / so_cong_chuan / 8 hours / 60 mins
             if record.luong_co_ban and record.so_cong_chuan:
                 rate = record.luong_co_ban / record.so_cong_chuan / 8 / 60
                 record.tien_phat = (record.tong_phut_di_muon + record.tong_phut_ve_som) * rate
             else:
                 record.tien_phat = 0

    @api.depends('luong_co_ban', 'phu_cap', 'tien_phat', 'so_cong_chuan', 'so_cong_thuc_te')
    def _compute_thuc_linh(self):
        for record in self:
            if record.so_cong_chuan and record.so_cong_chuan > 0:
                luong_theo_ngay = record.luong_co_ban / record.so_cong_chuan
                luong_thuc_te = luong_theo_ngay * record.so_cong_thuc_te
                record.thuc_linh = luong_thuc_te + record.phu_cap - record.tien_phat
            else:
                record.thuc_linh = 0

    def action_confirm(self):
        self.state = 'confirmed'

    def action_update_data(self):
        for record in self:
            # Recompute attendance records
            record._compute_cham_cong()
            # Force recompute of stored fields
            record._compute_so_cong_thuc_te()
            record._compute_tong_phut()
            record._compute_tien_phat()
            record._compute_thuc_linh()

    # AI Features
    giai_trinh_luong = fields.Text(string="Giải trình lương (AI)", readonly=True)

    def action_explain_salary_with_ai(self):
        for record in self:
            # Simulate AI processing
            explanation = f"Dựa trên dữ liệu chấm công tháng {record.thang_nam.strftime('%m/%Y')} của nhân viên {record.nhan_vien_id.ho_va_ten}:\n"
            explanation += f"- Mức lương cơ bản: {record.luong_co_ban:,.0f} VND.\n"
            
            if record.tong_phut_di_muon > 0:
                explanation += f"- Tổng số phút đi muộn: {record.tong_phut_di_muon} phút.\n"
                explanation += f"  -> Hệ thống đã trừ: {record.tien_phat:,.0f} VND (Tỷ lệ trừ dựa trên mức lương cơ bản).\n"
            else:
                explanation += "- Nhân viên đi làm đầy đủ, không bị trừ phạt đi muộn.\n"
                
            explanation += f"-> Tổng thực lĩnh cuối cùng là: {record.thuc_linh:,.0f} VND."
            
            record.giai_trinh_luong = explanation

    def action_paid(self):
        self.state = 'paid'

    def action_send_telegram(self):
        for record in self:
            if not record.nhan_vien_id.telegram_chat_id:
                raise UserError("Nhân viên này chưa có Telegram Chat ID!")
            
            token = "YOUR_BOT_TOKEN_HERE" # User needs to replace this
            chat_id = record.nhan_vien_id.telegram_chat_id
            message = f"💰 THÔNG BÁO LƯƠNG: Chào {record.nhan_vien_id.ho_va_ten}, phiếu lương tháng {record.thang_nam.strftime('%m/%Y')} đã được xác nhận. Thực lĩnh: {record.thuc_linh:,.0f} VND."
            
            # API URL
            url = f"https://api.telegram.org/bot{token}/sendMessage"
            
            try:
                # In a real environment, you would un-comment the next line:
                # response = requests.post(url, data={'chat_id': chat_id, 'text': message})
                
                # For demo/academic purpose, we simulate success and log it
                _logger.info(f"SIMULATED TELEGRAM SEND: To {chat_id} - Content: {message}")
                
                # Log to chatter (if enabled) or just show a message
                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': 'Thành công (Giả lập)',
                        'message': f'Đã gửi tin nhắn đến ID {chat_id} (Xem log)',
                        'type': 'success',
                        'sticky': False,
                    }
                }
            except Exception as e:
                raise UserError(f"Lỗi gửi tin nhắn: {str(e)}")
