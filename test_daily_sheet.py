from datetime import date

def test_daily_sheet(env):
    DailySheet = env['quan_ly_cham_cong_ngay']
    BCC = env['bang_cham_cong']
    Employee = env['nhan_vien']
    
    today = date.today()
    
    # 1. Cleanup
    existing = DailySheet.search([('ngay_cham_cong', '=', today)])
    if existing:
        existing.unlink()
        
    # Also clean up BCC for today to allow clean creation
    existing_bcc = BCC.search([('ngay_cham_cong', '=', today)])
    if existing_bcc:
         existing_bcc.unlink()
         
    # 2. Create Daily Sheet
    print("Creating Daily Sheet...")
    daily = DailySheet.create({'ngay_cham_cong': today})
    
    # 3. Load Employees
    print("Loading Employees...")
    daily.action_load_employees()
    
    # 4. Verify
    # Count employees
    total_emps = Employee.search_count([])
    
    # Count linked BCC
    linked_bcc_count = len(daily.cham_cong_ids)
    
    print(f"Total Employees: {total_emps}")
    print(f"Linked BCC Records: {linked_bcc_count}")
    
    if total_emps == 0:
        print("WARNING: No employees in system to test.")
        return

    if linked_bcc_count == total_emps:
        print("SUCCESS: Created/Linked BCC for all employees.")
    else:
        print(f"FAIL: Expected {total_emps}, got {linked_bcc_count}")
        
    # Check default values
    example = daily.cham_cong_ids[0]
    print(f"First Record - Employee: {example.nhan_vien_id.ho_va_ten}")
    print(f"First Record - Shift: {example.ca_lam}")
    
    if example.ca_lam == 'Cả ngày':
        print("SUCCESS: Default shift is 'Cả ngày'.")
    else:
        print(f"FAIL: Default shift is {example.ca_lam}")

    env.cr.rollback()

if __name__ == '__main__':
    try:
        test_daily_sheet(env)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        env.cr.rollback()
