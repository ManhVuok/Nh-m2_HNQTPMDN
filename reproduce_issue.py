from datetime import date, datetime, time, timedelta

def test_integration(env):
    Employee = env['nhan_vien']
    BCC = env['bang_cham_cong']
    Salary = env['bang.luong']
    DotDK = env['dot_dang_ky']
    ShiftRequest = env['dang_ky_ca_lam_theo_ngay']
    
    # 1. Pick an employee
    emp = Employee.search([], limit=1)
    if not emp:
        print("No employee found!")
        return

    print(f"Testing with Employee: {emp.ho_va_ten}")

    today = date.today()
    
    # Cleanup previous runs
    existing_bcc = BCC.search([('nhan_vien_id', '=', emp.id), ('ngay_cham_cong', '=', today)])
    if existing_bcc:
        print("Deleting existing BCC...")
        existing_bcc.unlink()
        
    existing_salary = Salary.search([('nhan_vien_id', '=', emp.id), ('thang_nam', '=', today)])
    if existing_salary:
        print("Deleting existing Salary...")
        existing_salary.unlink()

    # 2. Setup Shift Registration
    dot_code = f'DOT-{today.strftime("%m%Y")}'
    dot = DotDK.search([('ma_dot', '=', dot_code)], limit=1)
    if not dot:
        dot = DotDK.create({
            'ma_dot': dot_code,
            'nam_dang_ky': str(today.year),
            'thang_dang_ky': str(today.month),
            'han_dang_ky': today - timedelta(days=1),
            'nhan_vien_ids': [(6, 0, [emp.id])]
        })
    else:
        dot.write({'nhan_vien_ids': [(4, emp.id)]})
    
    shift = ShiftRequest.search([('nhan_vien_id', '=', emp.id), ('ngay_lam', '=', today)], limit=1)
    if not shift:
        shift = ShiftRequest.create({
            'ma_dot_ngay': f'SHIFT-{today.strftime("%Y%m%d")}-{emp.id}',
            'dot_dang_ky_id': dot.id,
            'nhan_vien_id': emp.id,
            'ngay_lam': today,
            'ca_lam': 'Cả ngày',
        })
    
    # 3. Create Attendance Record (Late 30 mins)
    bcc = BCC.create({
        'nhan_vien_id': emp.id,
        'ngay_cham_cong': today,
        'gio_vao': datetime.combine(today, time(8, 0)), 
        'gio_ra': datetime.combine(today, time(17, 30)),
    })
    
    bcc.invalidate_cache()
    bcc = BCC.browse(bcc.id) 
    
    print(f"BCC Created. Shift: {bcc.dang_ky_ca_lam_id.ca_lam}")
    print(f"Minutes Late: {bcc.phut_di_muon}")
    
    # 4. Create Salary Slip
    salary = Salary.create({
        'nhan_vien_id': emp.id,
        'thang_nam': today,
        'luong_co_ban': 10000000
    })
    
    print(f"Salary Slip Created: {salary.name}")
    print(f"Total Late Minutes in Salary: {salary.tong_phut_di_muon}")
    
    # CALL UPDATE DATA manually to simulate button click
    print("Calling action_update_data()...")
    salary.action_update_data()
    print(f"Total Late Minutes in Salary (After Initial Update): {salary.tong_phut_di_muon}")
    
    if salary.tong_phut_di_muon != bcc.phut_di_muon:
         print("WARNING: Even after update, logic might be failing?")
    
    # 5. Modify Attendance (Increase Late to 60 mins)
    print("Modifying attendance to be 60 mins late (8:30 AM)...")
    bcc.write({
        'gio_vao': datetime.combine(today, time(8, 30))
    })
    
    print(f"New Minutes Late in BCC: {bcc.phut_di_muon}")
    
    # Simulate User Clicking Update Button
    print("User clicks 'Update Data'...")
    salary.action_update_data()
    
    # Check Salary again
    salary.invalidate_cache()
    salary = Salary.browse(salary.id)
    print(f"Total Late Minutes in Salary (After 2nd Update): {salary.tong_phut_di_muon}")
    
    if salary.tong_phut_di_muon != bcc.phut_di_muon:
        print("FAIL: Salary did not update after action_update_data.")
    else:
        print("SUCCESS: Salary updated automatically via action.")

    env.cr.rollback()

if __name__ == '__main__':
    try:
        test_integration(env)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        env.cr.rollback()
