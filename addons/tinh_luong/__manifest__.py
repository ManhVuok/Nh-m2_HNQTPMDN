# -*- coding: utf-8 -*-
{
    'name': "Tính Lương",
    'summary': "Module tính lương tự động từ chấm công",
    'description': """
        Module tính lương (Payroll) tích hợp với Nhân sự và Chấm công:
        - Tự động lấy dữ liệu chấm công để tính phạt đi muộn/về sớm.
        - Quản lý bảng lương hàng tháng.
        - Tích hợp AI giải thích lương.
        - Gửi thông báo qua Telegram.
    """,
    'author': "Nhom 5",
    'website': "",
    'category': 'Human Resources',
    'version': '0.1',
    'depends': ['base', 'nhan_su', 'cham_cong'],
    'data': [
        'security/ir.model.access.csv',
        'views/bang_luong_view.xml',
        'views/menu.xml',
    ],
    'demo': [],
    'license': 'LGPL-3',
}
