import random
from datetime import date

def generate_data(env):
    # 1. Create Departments if not enough
    Department = env['phong_ban']
    departments = Department.search([])
    if not departments:
        print("Creating dummy departments...")
        dep_data = [
            ('PKD', 'Phòng Kinh Doanh'), 
            ('PKT', 'Phòng Kỹ Thuật'), 
            ('PNS', 'Phòng Nhân Sự'), 
            ('PKTO', 'Phòng Kế Toán')
        ]
        for code, name in dep_data:
            departments += Department.create({
                'ma_phong_ban': code,
                'ten_phong_ban': name
            })
    
    # 2. Create Job Titles if not enough
    Job = env['chuc_vu']
    jobs = Job.search([])
    if not jobs:
        print("Creating dummy job titles...")
        job_data = [
            ('NV', 'Nhân viên'), 
            ('TP', 'Trưởng phòng'), 
            ('PP', 'Phó phòng'), 
            ('TTS', 'Thực tập sinh')
        ]
        for code, name in job_data:
            jobs += Job.create({
                'ma_chuc_vu': code,
                'ten_chuc_vu': name
            })

    # 3. Create Employees
    Employee = env['nhan_vien']
    History = env['lich_su_cong_tac']
    
    existing_count = Employee.search_count([])
    start_index = existing_count + 1
    
    print(f"Generating 20 employees starting from index {start_index}...")
    
    first_names = ['Nguyễn', 'Trần', 'Lê', 'Phạm', 'Hoàng', 'Huỳnh', 'Phan', 'Vũ', 'Võ', 'Đặng']
    middle_names = ['Văn', 'Thị', 'Hữu', 'Minh', 'Đức', 'Thành', 'Bảo', 'Gia', 'Khánh']
    last_names = ['An', 'Bình', 'Cường', 'Dũng', 'Giang', 'Hải', 'Hùng', 'Khanh', 'Lan', 'Minh']
    
    for i in range(20):
        idx = start_index + i
        ho = random.choice(first_names)
        dem = random.choice(middle_names)
        ten = random.choice(last_names)
        
        emp_vals = {
            'ma_dinh_danh': f'NV{idx:03d}',
            'ho_ten_dem': f"{ho} {dem}",
            'ten': ten,
            'ngay_sinh': date(1990 + random.randint(0, 10), random.randint(1, 12), random.randint(1, 28)),
            'gioi_tinh': random.choice(['Nam', 'Nữ']),
            'que_quan': random.choice(['Hà Nội', 'Đà Nẵng', 'Hồ Chí Minh', 'Hải Phòng', 'Cần Thơ']),
            'email': f'nv{idx:03d}@example.com',
            'so_dien_thoai': f'090{idx:07d}',
        }
        
        # Check uniqueness just in case
        if Employee.search([('ma_dinh_danh', '=', emp_vals['ma_dinh_danh'])]):
             print(f"Skipping duplicate ID {emp_vals['ma_dinh_danh']}")
             continue
             
        emp = Employee.create(emp_vals)
        print(f"Created employee: {emp.ho_va_ten} ({emp.ma_dinh_danh})")
        
        # Add Job History (Assign Department & Job)
        History.create({
            'nhan_vien_id': emp.id,
            'phong_ban_id': random.choice(departments).id,
            'chuc_vu_id': random.choice(jobs).id,
            'loai_chuc_vu': 'Chính',
            'ngay_bat_dau': date.today(),
            'trang_thai': 'Đang giữ'
        })

    env.cr.commit()
    print("Data generation complete.")

if __name__ == '__main__':
    try:
        generate_data(env)
    except Exception as e:
        print(f"Error: {e}")
        env.cr.rollback()
