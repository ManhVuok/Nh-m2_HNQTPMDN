from datetime import date, datetime, time, timedelta

def test_salary_formula(env):
    Employee = env['nhan_vien']
    BCC = env['bang_cham_cong']
    Salary = env['bang.luong']
    
    emp = Employee.search([], limit=1)
    if not emp:
        print("No employee found!")
        return

    print(f"Testing Salary Formula with Employee: {emp.ho_va_ten}")
    # Set Base Salary to 26,000,000 for easy math (1M per day)
    emp.write({'muc_luong_co_ban': 26000000})
    
    today = date.today()
    start_of_month = today.replace(day=1)
    # End of month approx
    if today.month == 12:
        end_of_month = today.replace(year=today.year+1, month=1, day=1)
    else:
        end_of_month = today.replace(month=today.month+1, day=1)
    
    # 1. RIGOROUS Cleanup
    print("Cleaning up ALL BCC and Salary for this month...")
    existing_bcc = BCC.search([
        ('nhan_vien_id', '=', emp.id), 
        ('ngay_cham_cong', '>=', start_of_month),
        ('ngay_cham_cong', '<', end_of_month)
    ])
    if existing_bcc: 
        print(f"Deleting {len(existing_bcc)} existing BCC records.")
        existing_bcc.unlink()
    
    existing_salary = Salary.search([
        ('nhan_vien_id', '=', emp.id), 
        ('thang_nam', '>=', start_of_month),
         ('thang_nam', '<', end_of_month)
    ])
    if existing_salary: 
        print(f"Deleting {len(existing_salary)} existing Salary records.")
        existing_salary.unlink()

    # 2. Create Attendance
    yesterday = today - timedelta(days=1)
    
    # Day 1: Full Day (Cả ngày) -> 1.0 day
    bcc1 = BCC.create({
        'nhan_vien_id': emp.id,
        'ngay_cham_cong': yesterday,
        'ca_lam': 'Cả ngày',
        'gio_vao': datetime.combine(yesterday, time(8, 0)), # Late 30 mins
        'gio_ra': datetime.combine(yesterday, time(17, 30)),
    })
    
    # Day 2: Half Day (Sáng) -> 0.5 day
    bcc2 = BCC.create({
        'nhan_vien_id': emp.id,
        'ngay_cham_cong': today,
        'ca_lam': 'Sáng',
        'gio_vao': datetime.combine(today, time(8, 0)), # Late 30 mins
        'gio_ra': datetime.combine(today, time(12, 0)),
    })
    
    # Total Actual Days = 1.5
    # Total Late = 30 + 30 = 60 mins.
    
    # 3. Create Salary Slip
    salary = Salary.create({
        'nhan_vien_id': emp.id,
        'thang_nam': today,
        'so_cong_chuan': 26.0 # Default
    })
    
    # 4. Trigger Calculation
    salary.action_update_data()
    
    # 5. Verify and Debug
    print("-" * 20)
    print(f"DEBUG: Found {len(salary.cham_cong_ids)} attached BCC records:")
    for cc in salary.cham_cong_ids:
        print(f" - {cc.ngay_cham_cong}: {cc.ca_lam} (Late: {cc.phut_di_muon})")
    print("-" * 20)
    
    print(f"Standard Days: {salary.so_cong_chuan}")
    print(f"Actual Days: {salary.so_cong_thuc_te}")
    print(f"Total Late: {salary.tong_phut_di_muon}")
    print(f"Penalty: {salary.tien_phat:,.0f}")
    print(f"Net Salary: {salary.thuc_linh:,.0f}")
    
    expected_actual_days = 1.5
    expected_penalty_rate = (26000000 / 26 / 8 / 60)
    expected_penalty = salary.tong_phut_di_muon * expected_penalty_rate
    expected_work_pay = (26000000 / 26 * 1.5)
    expected_net = expected_work_pay - expected_penalty
    
    print(f"EXPECTED: Actual={expected_actual_days}, Penalty={expected_penalty:,.0f}, Net={expected_net:,.0f}")
    
    if salary.so_cong_thuc_te == expected_actual_days:
        print("SUCCESS: Actual/Standard days calculated correctly.")
    else:
        print(f"FAIL: Actual days {salary.so_cong_thuc_te} != {expected_actual_days}")
        
    if abs(salary.thuc_linh - expected_net) < 1000: # Tolerance 
        print("SUCCESS: Net Salary calculated correctly.")
    else:
        print(f"FAIL: Net Salary {salary.thuc_linh:,.0f} != Calculated {expected_net:,.0f}")

    env.cr.rollback()

if __name__ == '__main__':
    try:
        test_salary_formula(env)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        env.cr.rollback()
