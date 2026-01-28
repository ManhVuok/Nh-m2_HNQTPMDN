from datetime import date, datetime, time

def test_simplified_workflow(env):
    Employee = env['nhan_vien']
    BCC = env['bang_cham_cong']
    
    emp = Employee.search([], limit=1)
    if not emp:
        print("No employee found!")
        return

    print(f"Testing Simplified Workflow with Employee: {emp.ho_va_ten}")
    today = date.today()
    
    # Clean up previous BCC for today
    existing_bcc = BCC.search([('nhan_vien_id', '=', emp.id), ('ngay_cham_cong', '=', today)])
    if existing_bcc:
         existing_bcc.unlink()

    # Create BCC without Shift Registration
    print("Creating Attendance record without Shift Registration...")
    bcc = BCC.create({
        'nhan_vien_id': emp.id,
        'ngay_cham_cong': today,
        'ca_lam': 'Cả ngày', # Explicitly selecting shift
        'gio_vao': datetime.combine(today, time(8, 0)), # Late 30 mins (Standard 7:30)
        'gio_ra': datetime.combine(today, time(17, 30)),
    })
    
    # Invalidate cache to be sure we get computed values
    bcc.invalidate_cache()
    bcc = BCC.browse(bcc.id)
    
    print(f"BCC Created ID: {bcc.id}")
    print(f"Shift (Ca lam): {bcc.ca_lam}")
    print(f"Dang Ky ID: {bcc.dang_ky_ca_lam_id}") # Should be Empty
    print(f"Gio Vao Ca: {bcc.gio_vao_ca}")
    print(f"Minutes Late: {bcc.phut_di_muon}")
    
    if not bcc.dang_ky_ca_lam_id and bcc.gio_vao_ca:
        print("SUCCESS: Shift times computed without Registration object!")
    else:
        print("FAIL: Shift times not computed or Registration object surprisingly found.")
        
    if bcc.phut_di_muon == 30.0:
        print("SUCCESS: Late minutes calculated correctly.")
    else:
        print(f"FAIL: Late minutes incorrect. Expected 30.0, Got {bcc.phut_di_muon}")

    env.cr.rollback()

if __name__ == '__main__':
    try:
        test_simplified_workflow(env)
    except Exception as e:
        print(f"Error: {e}")
        env.cr.rollback()
