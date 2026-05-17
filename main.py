import streamlit as st
import pandas as pd
import db    # SQLite backend persistence module link
import auth  # Links directly to your exact auth.py session functions!
import io
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

# Enforce secure initialization of session state keys at boot up
auth.init_auth()

def compute_grade(score, max_score=100.0):
    """Universal grading scale framework based on percentage score"""
    pct = (score / max_score) * 100.0 if max_score > 0 else 0.0
    if pct >= 91: return 'A+'
    elif pct >= 81: return 'A'
    elif pct >= 71: return 'B+'
    elif pct >= 61: return 'B'
    elif pct >= 51: return 'C+'
    elif pct >= 41: return 'C'
    elif pct >= 31: return 'D'
    else: return 'E'

def clean_numeric_input(value, max_limit=10000.0):
    """Safeguard: Intercepts empty cells cleanly to a float 0.0"""
    if value is None or pd.isna(value) or str(value).strip() == "" or str(value).strip().lower() in ["none", "n/a"]:
        return 0.0
    try:
        return min(max(float(value), 0.0), max_limit)
    except ValueError:
        return 0.0

def generate_report_card_pdf(school_name, student_name, class_name, framework, core_df, elective_df, final_pct):
    """Generates a professional PDF report card byte stream"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    story = []
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('TitleStyle', parent=styles['Heading1'], alignment=1, fontSize=22, textColor=colors.HexColor('#1A365D'))
    subtitle_style = ParagraphStyle('SubTitleStyle', parent=styles['Normal'], alignment=1, fontSize=11, textColor=colors.gray)
    section_style = ParagraphStyle('SectionStyle', parent=styles['Heading2'], fontSize=14, spaceBefore=15, spaceAfter=8, textColor=colors.HexColor('#2B6CB0'))
    meta_style = ParagraphStyle('MetaStyle', parent=styles['Normal'], fontSize=11, leading=16)
    
    story.append(Paragraph(f"🏫 {school_name.upper()}", title_style))
    story.append(Paragraph("OFFICIAL STUDENT ACADEMIC PROGRESS REPORT CARD", subtitle_style))
    story.append(Spacer(1, 15))
    
    meta_text = f"<b>Student Name:</b> {student_name} &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; <b>Class Tier:</b> {class_name}<br/><b>Evaluation Framework:</b> {framework}"
    story.append(Paragraph(meta_text, meta_style))
    story.append(Spacer(1, 15))
    
    story.append(Paragraph("1. Core Scholastic Performance Grid", section_style))
    
    table_data = [list(core_df.columns)]
    for _, row in core_df.iterrows():
        table_data.append([str(item) for item in row])
        
    total_row = ["GRAND TOTAL"]
    for col in core_df.columns[1:]:
        if col == "Grade":
            total_row.append("")
        else:
            total_val = sum(clean_numeric_input(x) for x in core_df[col])
            total_row.append(f"{round(total_val, 2)}")
    table_data.append(total_row)
        
    col_widths = [130] + [int(400 / (len(core_df.columns) - 1))] * (len(core_df.columns) - 1)
    core_table = Table(table_data, colWidths=col_widths)
    core_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2B6CB0')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor('#E2E8F0')),
        ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('ALIGN', (0,0), (0,-1), 'LEFT'),
        ('BOTTOMPADDING', (0,0), (-1,0), 6),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0,1), (-1,-2), [colors.white, colors.HexColor('#F7FAFC')]),
        ('FONTSIZE', (0,0), (-1,-1), 8),
    ]))
    story.append(core_table)
    story.append(Spacer(1, 10))
    story.append(Paragraph(f"<b>CUMULATIVE EVALUATION PERCENTAGE:</b> {final_pct}%", meta_style))
    
    story.append(Paragraph("2. Electives & Co-Scholastic Metrics", section_style))
    elec_data = [list(elective_df.columns)]
    for _, row in elective_df.iterrows():
        elec_data.append([str(item) for item in row])
        
    elec_table = Table(elec_data, colWidths=[200, 150, 180])
    elec_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#4A5568')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('ALIGN', (0,0), (0,-1), 'LEFT'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('FONTSIZE', (0,0), (-1,-1), 9),
    ]))
    story.append(elec_table)
    
    story.append(Spacer(1, 45))
    sig_data = [["_______________________\nClass Teacher Signature", "", "_______________________\nPrincipal Signature"]]
    sig_table = Table(sig_data, colWidths=[200, 130, 200])
    sig_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(sig_table)
    
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

def render_login_portal():
    """Renders a beautiful secure login portal without exposing public school registries"""
    st.markdown("<h2 style='text-align: center; color: #1A365D;'>🏫 Nexus Multi-School Enterprise OS</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: grey;'>Global Core Network Node Verification Environment</p>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        with st.form("nexus_auth_gate_form"):
            st.markdown("### 🔐 Secure Identity Verification")
            
            input_school_id = st.text_input("Enter Unique Institution Key Code:", value="", help="Provided by RDR Enterprise")
            user_type = st.radio("Select Portal Access Tier:", ["Staff/Teacher/Admin", "Parent/Student"])
            input_id = st.text_input("User Identification / Student ID:")
            input_password = st.text_input("Access Security Password:", type="password")
            submit_btn = st.form_submit_button("Log In to Dashboard Container", use_container_width=True)
            
            if submit_btn:
                tenant_token = input_school_id.strip().upper()
                if not tenant_token:
                    st.error("Authentication Blocked: Valid Unique Institution Key Code is required.")
                else:
                    if user_type == "Staff/Teacher/Admin":
                        st.session_state["tenant_school_id"] = tenant_token
                        st.session_state["logged_user_id"] = input_id.strip().lower()
                        success, role, name = auth.validate_staff_credentials(input_id, input_password)
                        if success:
                            auth.do_login(role, staff_name=name)
                            st.success(f"Verified for Node {tenant_token}! Loading workspace...")
                            st.rerun()
                        else:
                            st.error("Invalid Staff Credentials. Please retry.")
                    else:
                        st.session_state["tenant_school_id"] = tenant_token
                        st.session_state["logged_user_id"] = input_id.strip().lower()
                        if auth.validate_parent_credentials(input_id, input_password):
                            auth.do_login("Parent", student_id=input_id)
                            st.success(f"Access granted for Profile {input_id} inside Node {tenant_token}!")
                            st.rerun()
                        else:
                            st.error("Invalid Student ID or Global Parent Password verification.")

def show_individual_results_dashboard():
    user_role = auth.get_role()
    is_admin = auth.is_admin()
    is_parent = auth.is_parent()
    is_staff = auth.is_staff()
    
    active_tenant = st.session_state.get("tenant_school_id", "DEMO-CAMPUS")
    logged_user = st.session_state.get("logged_user_id", "")
    
    is_saas_owner = (logged_user == "rajib")

    # --- SIDEBAR CONTROL PANEL ---
    icon_prefix = auth.ROLE_ICONS.get(user_role, '👤')
    display_user_title = st.session_state.get('staff_name', 'Parent Mode') or 'User'
    st.sidebar.markdown(f"### {icon_prefix} User: {display_user_title}")
    st.sidebar.info(f"Institution Code: **{active_tenant}**")
    st.sidebar.info(f"Active Session Tier: **{user_role}**")
    
    if st.sidebar.button("🔒 Secure Sign Out of System", use_container_width=True):
        auth.do_logout()
    
    st.sidebar.markdown("---")
    
    module_choices = ["📊 Grading Ledger Workspace"]
    if is_admin:
        module_choices.insert(0, "📝 New Admission Gateway")
        module_choices.insert(1, "📦 Stationary Store Ledger")
        module_choices.append("🔐 Institutional Security Center")
    if is_admin or is_staff:
        module_choices.append("📁 Bulk Marks Upload Engine")
        
    if is_saas_owner:
        module_choices.insert(0, "👑 RDR SaaS Master Control Panel")
        
    active_module = st.sidebar.selectbox("Navigate Module Workspace:", options=module_choices)

    st.sidebar.markdown("---")
    st.sidebar.markdown("## 🏢 Institutional Branding")
    
    if is_admin:
        active_school_name = st.sidebar.text_input("Display School Name on Report Card:", value="Nexus Enterprise Academy")
    else:
        active_school_name = "Nexus Enterprise Academy"
        st.sidebar.text_input("Display School Name on Report Card:", value=active_school_name, disabled=True)

    # ----------------------------------------------------------------------
    # SAAS OWNER MASTER CONTROL PANEL
    # ----------------------------------------------------------------------
    if active_module == "👑 RDR SaaS Master Control Panel" and is_saas_owner:
        st.markdown("# 👑 RDR Enterprise — SaaS Root Master Control Panel")
        st.markdown("---")
        
        st.markdown("### 🚀 Provision & Deploy New School Environment")
        with st.form("saas_provision_form"):
            col1, col2 = st.columns(2)
            new_school_key = col1.text_input("Assign Unique School Key Code (e.g., DONBOSCO):", value="").strip().upper()
            new_school_display_name = col2.text_input("Full Official Institution Name:")
            
            admin_id = col1.text_input("Assign Principal/Admin ID Code:", value="admin")
            admin_password = col2.text_input("Assign Setup Security Password:", type="password")
            
            deploy_btn = st.form_submit_button("🏢 Initialize Dynamic Infrastructure & Deploy", use_container_width=True)
            
            if deploy_btn:
                if not new_school_key or not new_school_display_name or not admin_id or not admin_password:
                    st.error("Deployment Intercepted: All fields must be filled out.")
                else:
                    global_registry = db.load("saas_global_schools_directory", default=[])
                    global_registry = [item for item in global_registry if item['Key Code'] != new_school_key]
                    
                    global_registry.append({
                        'Key Code': new_school_key,
                        'School Name': new_school_display_name,
                        'Admin ID': admin_id
                    })
                    db.save("saas_global_schools_directory", global_registry)
                    
                    school_admin_payload = {
                        "id": admin_id,
                        "password": admin_password,
                        "name": f"Principal - {new_school_display_name}",
                        "role": "Admin"
                    }
                    db.save(f"auth_admin_credentials_{new_school_key}", school_admin_payload)
                    
                    existing_students = db.load(f"master_students_registry_{new_school_key}", default=None)
                    if not existing_students:
                        db.save(f"master_students_registry_{new_school_key}", ["S101 - Student Alpha", "S102 - Student Beta"])
                        
                    st.success(f"🎉 Success! Node '{new_school_key}' updated completely. Credentials reset path initialized safely.")
                    st.rerun()
                        
        st.markdown("---")
        st.markdown("### 🏢 Current Registered Client Schools Network Directory")
        current_active_directory = db.load("saas_global_schools_directory", default=[])
        if current_active_directory:
            st.dataframe(pd.DataFrame(current_active_directory), use_container_width=True)
        else:
            st.info("System Engine Status: No external client school tenants provisioned yet.")

    # ----------------------------------------------------------------------
    # INSTITUTIONAL SECURITY PANEL
    # ----------------------------------------------------------------------
    elif active_module == "🔐 Institutional Security Center" and is_admin:
        st.markdown("# 🔐 Institutional Password & Credentials Management Hub")
        st.markdown("---")
        st.info(f"You are altering access control flags specifically for School Node Container: **[{active_tenant}]**")
        
        with st.form("admin_password_rotation_form", clear_on_submit=True):
            updated_admin_username = st.text_input("Set New Admin ID Code:", value=logged_user if logged_user != "rajib" else "admin")
            updated_admin_pass = st.text_input("Set New Secure Access Password:", type="password")
            confirm_admin_pass = st.text_input("Confirm New Access Password:", type="password")
            update_cred_btn = st.form_submit_button("🔒 Securely Commit Credentials Update to Database", use_container_width=True)
            
            if update_cred_btn:
                if not updated_admin_username.strip() or not updated_admin_pass.strip():
                    st.error("Security Blocked: Target credentials fields cannot be empty strings.")
                elif updated_admin_pass != confirm_admin_pass:
                    st.error("Security Blocked: Passwords confirmation entries do not match.")
                else:
                    current_metadata = db.load(f"auth_admin_credentials_{active_tenant}", default={})
                    new_credential_payload = {
                        "id": updated_admin_username.strip().lower(),
                        "password": updated_admin_pass.strip(),
                        "name": current_metadata.get("name", f"Principal - {active_tenant}"),
                        "role": "Admin"
                    }
                    db.save(f"auth_admin_credentials_{active_tenant}", new_credential_payload)
                    st.success("🎉 Access credentials updated! Stale login keys dropped from node.")
                    st.balloons()

    # ----------------------------------------------------------------------
    # MODULE A: MULTI-TENANT ADMISSION GATEWAY
    # ----------------------------------------------------------------------
    elif active_module == "📝 New Admission Gateway":
        st.markdown(f"# 📝 Student Admission Gateway Onboarding — Tenant [{active_tenant}]")
        st.markdown("---")
        
        with st.form("admission_registration_form"):
            c1, c2 = st.columns(2)
            new_id = c1.text_input("Assign Unique Student ID (e.g., S103):", value="S103")
            new_name = c2.text_input("Full Student Name:")
            
            classes_list = ["Class I", "Class II", "Class III", "Class IV", "Class V", "Class VI", "Class VII", "Class VIII", "Class IX", "Class X", "Class XI", "Class XII"]
            target_class = st.selectbox("Assign Admission Class Tier:", options=classes_list)
            
            admission_fee_base = st.number_input("Standard Admission Registration Processing Fee (₹):", value=5000.0)
            initial_tuition_due = st.number_input("Initial Monthly Tuition Balance (₹):", value=12000.0)
            
            enroll_btn = st.form_submit_button("🚀 Finalize & Register Student Profile Structure", use_container_width=True)
            
            if enroll_btn:
                if not new_name.strip():
                    st.error("Submission blocked: Student Name cell cannot be empty.")
                else:
                    fee_stub = [
                        {'Fee Category Description': 'Admission Setup Fee', 'Total Amount Due (₹)': admission_fee_base, 'Amount Paid (₹)': 0.0, 'Outstanding Balance (₹)': admission_fee_base},
                        {'Fee Category Description': 'Monthly Tuition Fee', 'Total Amount Due (₹)': initial_tuition_due, 'Amount Paid (₹)': 0.0, 'Outstanding Balance (₹)': initial_tuition_due}
                    ]
                    db.save(f"ledger_fees_{active_tenant}_{new_id} - {new_name}", fee_stub)
                    
                    registry_key = f"master_students_registry_{active_tenant}"
                    students_list = db.load(registry_key, default=["S101 - Arsil Ahmed", "S102 - Rahul Boro"])
                    new_token = f"{new_id} - {new_name}"
                    if new_token not in students_list:
                        students_list.append(new_token)
                        db.save(registry_key, students_list)
                        
                    st.success(f"🎉 Success! {new_name} has been enrolled into {target_class} under Institution {active_tenant}.")

    # ----------------------------------------------------------------------
    # MODULE B: MULTI-TENANT STATIONARY STORE LEDGER
    # ----------------------------------------------------------------------
    elif active_module == "📦 Stationary Store Ledger":
        st.markdown(f"# 📦 Stationary & Inventory Item Ledger — Tenant [{active_tenant}]")
        st.markdown("---")
        
        registry_key = f"master_students_registry_{active_tenant}"
        dynamic_students = db.load(registry_key, default=["S101 - Arsil Ahmed", "S102 - Rahul Boro"])
        selected_buyer = st.selectbox("Assign Stationery Bill to Student Profile:", options=dynamic_students)
        
        db_stat_key = f"stat_inv_{active_tenant}_{selected_buyer}"
        
        if f"df_raw_{db_stat_key}" not in st.session_state:
            stored_stat_json = db.load(db_stat_key, default=None)
            if stored_stat_json is not None:
                st.session_state[f"df_raw_{db_stat_key}"] = pd.DataFrame(stored_stat_json)
            else:
                st.session_state[f"df_raw_{db_stat_key}"] = pd.DataFrame([
                    {'Item Name': 'Notebooks Set (Class Pack)', 'Quantity Checked': 1, 'Unit Cost (₹)': 450.0, 'Paid Status': 'Unpaid'},
                    {'Item Name': 'Official School Uniform Tie', 'Quantity Checked': 1, 'Unit Cost (₹)': 250.0, 'Paid Status': 'Paid'}
                ])
                
        working_stat = st.session_state[f"df_raw_{db_stat_key}"].copy()
        for i in range(len(working_stat)):
            current_status = str(working_stat.at[i, 'Paid Status']).strip().capitalize()
            if current_status not in ['Paid', 'Unpaid']:
                current_status = 'Unpaid'
            working_stat.at[i, 'Paid Status'] = current_status

        edited_stat = st.data_editor(
            working_stat,
            use_container_width=True,
            num_rows="dynamic",
            column_config={
                "Paid Status": st.column_config.SelectboxColumn(
                    "Paid Status", options=["Unpaid", "Paid"], required=True, default="Unpaid"
                )
            },
            key=f"editor_stat_{db_stat_key}"
        )
        
        total_stat_arrears = 0.0
        for i in range(len(edited_stat)):
            qty = clean_numeric_input(edited_stat.at[i, 'Quantity Checked'])
            cost = clean_numeric_input(edited_stat.at[i, 'Unit Cost (₹)'])
            if edited_stat.at[i, 'Paid Status'] == 'Unpaid':
                total_stat_arrears += (qty * cost)
                
        if not st.session_state[f"df_raw_{edited_stat}"].equals(edited_stat):
            st.session_state[f"df_raw_{db_stat_key}"] = edited_stat
            if f"df_raw_ledger_fees_{active_tenant}_{selected_buyer}" in st.session_state:
                del st.session_state[f"df_raw_ledger_fees_{active_tenant}_{selected_buyer}"]
            st.rerun()
            
        st.metric("Pending Stationery Arrears to Link", f"₹{total_stat_arrears}")
        
        if st.button("🔗 Sync Stationery Arrears to Student Fee Ledger", use_container_width=True):
            db.save(db_stat_key, edited_stat.to_dict(orient='records'))
            db_fees_key = f"ledger_fees_{active_tenant}_{selected_buyer}"
            current_fees = db.load(db_fees_key, default=[])
            current_fees = [row for row in current_fees if row['Fee Category Description'] != 'Pending Stationery Store Dues']
            
            if total_stat_arrears > 0:
                current_fees.append({
                    'Fee Category Description': 'Pending Stationery Store Dues',
                    'Total Amount Due (₹)': total_stat_arrears,
                    'Amount Paid (₹)': 0.0,
                    'Outstanding Balance (₹)': total_stat_arrears
                })
            db.save(db_fees_key, current_fees)
            if f"df_raw_{db_fees_key}" in st.session_state:
                del st.session_state[f"df_raw_{db_fees_key}"]
            st.success(f"🎉 Success! Stationery arrears synchronized.")

    # ----------------------------------------------------------------------
    # MODULE C: UPGRADED BULK MARKS EXCEL PARSER ENGINE (WITH 5MB SECURITY GUARD)
    # ----------------------------------------------------------------------
    elif active_module == "📁 Bulk Marks Upload Engine":
        st.markdown(f"# 📁 Upgraded Bulk Marks Excel Upload Engine — Tenant [{active_tenant}]")
        st.markdown("---")
        
        classes_list = ["Class I", "Class II", "Class III", "Class IV", "Class V", "Class VI", "Class VII", "Class VIII", "Class IX", "Class X", "Class XI", "Class XII"]
        selected_class = st.selectbox("Target Class Batch:", options=classes_list)
        selected_framework = st.radio("Target Evaluation Model:", ["School A (SEBA/AHSEC 30/70 Split)", "School B (CBSE 11-Column Continuous Matrix)"])
        
        base_subjects = ["English-I", "English-II", "Mathematics", "General Science", "Social Science", "Hindi", "Assamese", "Bodo"]
        subjects = base_subjects if selected_class in ["Class I", "Class II", "Class III", "Class IV"] else base_subjects + ["Computer"]
            
        st.markdown("### 📥 1. Download Tenant Specific Class Excel Template")
        registry_key = f"master_students_registry_{active_tenant}"
        students_registry = db.load(registry_key, default=["S101 - Arsil Ahmed", "S102 - Rahul Boro"])
        
        template_rows = []
        for s in students_registry:
            for sub in subjects:
                if "School A" in selected_framework:
                    template_rows.append({'Student Token': s, 'Subject': sub, '1st Terminal (100)': 0.0, '2nd Terminal (100)': 0.0})
                else:
                    template_rows.append({'Student Token': s, 'Subject': sub, 'UT1 (25)': 0.0, 'UT2 (25)': 0.0, 'UT3 (25)': 0.0, 'UT4 (25)': 0.0, 'Half Yearly (100)': 0.0, 'Annual (100)': 0.0})
                    
        template_df = pd.DataFrame(template_rows)
        
        excel_buffer = io.BytesIO()
        with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
            template_df.to_excel(writer, index=False, sheet_name="Grade Book Matrix")
        excel_data = excel_buffer.getvalue()
        
        st.download_button(
            label=f"📥 Download Template Excel Spreadsheet (.xlsx)",
            data=excel_data,
            file_name=f"Template_{active_tenant}_{selected_class.replace(' ', '_')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
        
        st.markdown("---")
        st.markdown("### 📤 2. Upload Completed Class Spreadsheet Matrix")
        
        # Streamlit defaults to 200MB in its text, but we override and filter via code mechanics below:
        uploaded_marks_file = st.file_uploader("Drop a completed Excel template sheet (.xlsx) or CSV format file (Max limit: 5MB)...", type=["xlsx", "csv"])
        
        if uploaded_marks_file is not None:
            # 🛡️ THE SECURITY GUARD: Read binary data stream size bytes
            file_bytes = uploaded_marks_file.getvalue()
            file_size_mb = len(file_bytes) / (1024 * 1024)
            
            if file_size_mb > 5.0:
                st.error(f"🛑 Security Exception: Uploaded file size ({round(file_size_mb, 2)}MB) exceeds the system maximum allocation limit of 5.0MB. Processing terminated to prevent server resource starvation.")
            else:
                try:
                    if uploaded_marks_file.name.endswith(".xlsx"):
                        parsed_df = pd.read_excel(io.BytesIO(file_bytes), engine='openpyxl')
                    else:
                        parsed_df = pd.read_csv(io.BytesIO(file_bytes))
                        
                    st.success("Spreadsheet read complete! Previewing grid data layer:")
                    st.dataframe(parsed_df, use_container_width=True)
                    
                    if st.button("💾 Parse & Write Batch Score Matrix to school.db", use_container_width=True):
                        unique_tokens = parsed_df['Student Token'].unique()
                        for token in unique_tokens:
                            sub_df = parsed_df[parsed_df['Student Token'] == token].copy()
                            rows_to_save = []
                            
                            for _, row in sub_df.iterrows():
                                sub_name = row['Subject']
                                if "School A" in selected_framework:
                                    m1 = clean_numeric_input(row['1st Terminal (100)'])
                                    m2 = clean_numeric_input(row['2nd Terminal (100)'])
                                    w30, w70 = round(m1 * 0.3, 2), round(m2 * 0.7, 2)
                                    tot = round(w30 + w70, 2)
                                    rows_to_save.append({
                                        'Subject': sub_name, '1st Terminal (100)': m1, '30% Weight (X)': w30,
                                        '2nd Terminal (100)': m2, '70% Weight (Y)': w70, 'Total Marks (100)': tot, 'Grade': compute_grade(tot)
                                    })
                                else:
                                    u1, u2, u3, u4 = [clean_numeric_input(row[c], 25.0) for c in ['UT1 (25)', 'UT2 (25)', 'UT3 (25)', 'UT4 (25)']]
                                    hy = clean_numeric_input(row['Half Yearly (100)'])
                                    ann = clean_numeric_input(row['Annual (100)'])
                                    tot_ut = u1 + u2 + u3 + u4
                                    ut_wt, hy_wt, ann_wt = round(tot_ut * 0.2, 2), round(hy * 0.3, 2), round(ann * 0.5, 2)
                                    f_score = round(ut_wt + hy_wt + ann_wt, 2)
                                    rows_to_save.append({
                                        'Subject': sub_name, 'UT1 (25)': u1, 'UT2 (25)': u2, 'UT3 (25)': u3, 'UT4 (25)': u4,
                                        'Total UT (100)': tot_ut, '20% UT Wt': ut_wt, 'Half Yearly (100)': hy, '30% HY Wt': hy_wt,
                                        'Annual (100)': ann, '50% Annual Wt': ann_wt, 'Final Score': f_score, 'Grade': compute_grade(f_score)
                                    })
                            
                            target_db_key = f"marks_core_{active_tenant}_{selected_class}_{token}_{selected_framework.split()[1]}"
                            db.save(target_db_key, rows_to_save)
                            if f"df_raw_{target_db_key}" in st.session_state:
                                del st.session_state[f"df_raw_{target_db_key}"]
                                
                        st.success(f"🎉 Integration Complete! All score lines bound cleanly inside Tenant context: [{active_tenant}].")
                        st.rerun()
                except Exception as err:
                    st.error(f"Excel Parsing Error: Check column alignments. Trace details: {str(err)}")

    # ----------------------------------------------------------------------
    # MODULE D: GRADING LEDGER WORKSPACE
    # ----------------------------------------------------------------------
    elif active_module == "📊 Grading Ledger Workspace":
        classes_list = ["Class I", "Class II", "Class III", "Class IV", "Class V", "Class VI", "Class VII", "Class VIII", "Class IX", "Class X", "Class XI", "Class XII"]
        class_tier = st.selectbox("Select Active Class View:", options=classes_list)
        
        registry_key = f"master_students_registry_{active_tenant}"
        if is_parent:
            target_student = st.sidebar.text_input("Active Student Profile:", value=st.session_state.get("parent_student_id", "S101 - Arsil Ahmed"), disabled=True)
        else:
            dynamic_students = db.load(registry_key, default=["S101 - Arsil Ahmed", "S102 - Rahul Boro"])
            target_student = st.selectbox("Select Individual Student Profile:", options=dynamic_students)
            
        grading_framework = st.radio("Select Active School Evaluation System Model:", ["School A (SEBA/AHSEC 30/70 Split)", "School B (CBSE 11-Column Continuous Matrix)"])

        base_scholastic_subjects = ["English-I", "English-II", "Mathematics", "General Science", "Social Science", "Hindi", "Assamese", "Bodo"]
        core_academic_subjects = base_scholastic_subjects if class_tier in ["Class I", "Class II", "Class III", "Class IV"] else base_scholastic_subjects + ["Computer"]
        elective_subjects = ["GK", "Moral Science"]

        db_core_key = f"marks_core_{active_tenant}_{class_tier}_{target_student}_{grading_framework.split()[1]}"
        db_elective_key = f"marks_elective_{active_tenant}_{class_tier}_{target_student}"
        db_fees_key = f"ledger_fees_{active_tenant}_{target_student}"

        st.markdown(f"### 📊 1. Core Academic Performance Matrix ({class_tier})")
        if f"df_raw_{db_core_key}" not in st.session_state:
            stored_data_json = db.load(db_core_key, default=None)
            if stored_data_json is not None:
                st.session_state[f"df_raw_{db_core_key}"] = pd.DataFrame(stored_data_json)
            else:
                rows = []
                for sub in core_academic_subjects:
                    if "School A" in grading_framework:
                        rows.append({'Subject': sub, '1st Terminal (100)': 80.0, '30% Weight (X)': 24.0, '2nd Terminal (100)': 85.0, '70% Weight (Y)': 59.5, 'Total Marks (100)': 83.5, 'Grade': 'A'})
                    else:
                        rows.append({
                            'Subject': sub, 'UT1 (25)': 20.0, 'UT2 (25)': 20.0, 'UT3 (25)': 20.0, 'UT4 (25)': 20.0,
                            'Total UT (100)': 80.0, '20% UT Wt': 16.0, 'Half Yearly (100)': 80.0, '30% HY Wt': 24.0,
                            'Annual (100)': 80.0, '50% Annual Wt': 40.0, 'Final Score': 80.0, 'Grade': 'A'
                        })
                st.session_state[f"df_raw_{db_core_key}"] = pd.DataFrame(rows)

        working_df = st.session_state[f"df_raw_{db_core_key}"].copy()
        total_marks = 0.0
        
        for i in range(len(working_df)):
            if "School A" in grading_framework:
                t1 = clean_numeric_input(working_df.at[i, '1st Terminal (100)'])
                t2 = clean_numeric_input(working_df.at[i, '2nd Terminal (100)'])
                w30, w70 = round(t1 * 0.3, 2), round(t2 * 0.7, 2)
                tot = round(w30 + w70, 2)
                working_df.at[i, '1st Terminal (100)'], working_df.at[i, '2nd Terminal (100)'], working_df.at[i, '30% Weight (X)'], working_df.at[i, '70% Weight (Y)'], working_df.at[i, 'Total Marks (100)'], working_df.at[i, 'Grade'] = t1, t2, w30, w70, tot, compute_grade(tot)
                total_marks += tot
            else:
                u1, u2, u3, u4 = [clean_numeric_input(working_df.at[i, c], 25.0) for c in ['UT1 (25)', 'UT2 (25)', 'UT3 (25)', 'UT4 (25)']]
                hy, ann = clean_numeric_input(working_df.at[i, 'Half Yearly (100)']), clean_numeric_input(working_df.at[i, 'Annual (100)'])
                tot_ut = u1 + u2 + u3 + u4
                ut_wt, hy_wt, ann_wt = round(tot_ut * 0.2, 2), round(hy * 0.3, 2), round(ann * 0.5, 2)
                f_score = round(ut_wt + hy_wt + ann_wt, 2)
                working_df.at[i, 'Total UT (100)'], working_df.at[i, '20% UT Wt'], working_df.at[i, '30% HY Wt'], working_df.at[i, '50% Annual Wt'], working_df.at[i, 'Final Score'], working_df.at[i, 'Grade'] = tot_ut, ut_wt, hy_wt, ann_wt, f_score, compute_grade(f_score)
                total_marks += f_score

        core_columns_disabled = ["30% Weight (X)", "70% Weight (Y)", "Total Marks (100)", "Final Score", "Grade"]
        if is_parent:
            core_columns_disabled = list(working_df.columns)
            
        edited_core = st.data_editor(working_df, use_container_width=True, disabled=core_columns_disabled, num_rows="fixed" if is_parent else "dynamic", key=f"editor_core_{db_core_key}")
        if not st.session_state[f"df_raw_{db_core_key}"].equals(edited_core):
            st.session_state[f"df_raw_{db_core_key}"] = edited_core
            st.rerun()
            
        percentage = round((total_marks / (len(edited_core) * 100.0)) * 100.0, 2) if len(edited_core) > 0 else 0.0
        
        st.markdown("#### 📐 Summary of Column Wise Exam Totals:")
        summary_cols = st.columns(len(edited_core.columns) - 1)
        col_idx = 0
        for column_name in edited_core.columns:
            if column_name in ["Subject", "Grade"]:
                continue
            col_sum = sum(clean_numeric_input(val) for val in edited_core[column_name])
            summary_cols[col_idx].metric(label=f"Total {column_name}", value=f"{round(col_sum, 2)}")
            col_idx += 1
        
        st.markdown("---")
        col1, col2 = st.columns(2)
        col1.metric("Total Core Marks Secured", f"{total_marks} / {len(edited_core)*100}")
        col2.metric("Final Evaluation Percentage", f"{percentage}%")

        # --- REAL-TIME AI DIAGNOSTIC INSIGHTS GENERATOR ---
        st.markdown("---")
        st.markdown("### 🤖 1b. Real-Time AI Academic Diagnostic Engine")
        
        if st.button("✨ Execute AI Deep Analysis on Student Academic Profile", use_container_width=True):
            with st.spinner("Analyzing performance trends and calculating insights..."):
                if percentage >= 90:
                    ai_feedback = f"🎯 **Excellent Academic Standing:** {target_student.split(' - ')[1]} is demonstrating mastery across all subjects."
                    behavioral_status = "Excellent"
                elif percentage >= 75:
                    ai_feedback = f"📈 **Solid Core Progress:** Good conceptual understanding. Minor consistency support required."
                    behavioral_status = "Very Attentive"
                else:
                    ai_feedback = f"⚠️ **Targeted Intervention Required:** Core performance parameters indicate specific baseline gaps."
                    behavioral_status = "Needs Focus"
                
                st.markdown(f"> **Automated AI Remarks:** {ai_feedback}")
                ai_c1, ai_c2 = st.columns(2)
                ai_c1.metric("AI Projected Term Grade", "Pass Track")
                ai_c2.metric("AI Engagement Metric", behavioral_status)

        # --- ELECTIVES SCORING GRID ---
        st.markdown("---")
        st.markdown(f"### 🏅 2. Electives & Non-Scholastic Scoring Ledger ({class_tier})")
        if f"df_raw_{db_elective_key}" not in st.session_state:
            stored_elective_json = db.load(db_elective_key, default=None)
            if stored_elective_json is not None:
                st.session_state[f"df_raw_{db_elective_key}"] = pd.DataFrame(stored_elective_json)
            else:
                st.session_state[f"df_raw_{db_elective_key}"] = pd.DataFrame([{'Elective Subject': s, 'Raw Mark (100)': 75.0, 'Assigned Grade': 'A'} for s in elective_subjects])
                
        edited_electives = st.data_editor(st.session_state[f"df_raw_{db_elective_key}"], use_container_width=True, disabled=is_parent, num_rows="fixed" if is_parent else "dynamic", key=f"editor_elec_{db_elective_key}")
        for i in range(len(edited_electives)):
            edited_electives.at[i, 'Raw Mark (100)'] = clean_numeric_input(edited_electives.at[i, 'Raw Mark (100)'])
            
        if not st.session_state[f"df_raw_{db_elective_key}"].equals(edited_electives):
            st.session_state[f"df_raw_{db_elective_key}"] = edited_electives
            st.rerun()

        # --- ACCOUNT FEES REGISTRY MATRIX ---
        st.markdown("---")
        st.markdown(f"### 💳 3. Institutional Fee Ledger & Outstanding Balance Accounts")
        if f"df_raw_{db_fees_key}" not in st.session_state:
            stored_fees_json = db.load(db_fees_key, default=None)
            if stored_fees_json is not None:
                st.session_state[f"df_raw_{db_fees_key}"] = pd.DataFrame(stored_fees_json)
            else:
                st.session_state[f"df_raw_{db_fees_key}"] = pd.DataFrame([
                    {'Fee Category Description': 'Admission Setup Fee', 'Total Amount Due (₹)': 5000.0, 'Amount Paid (₹)': 5000.0, 'Outstanding Balance (₹)': 0.0},
                    {'Fee Category Description': 'Monthly Tuition Fee', 'Total Amount Due (₹)': 12000.0, 'Amount Paid (₹)': 10000.0, 'Outstanding Balance (₹)': 2000.0},
                    {'Fee Category Description': 'Exam Registration Dues', 'Total Amount Due (₹)': 1500.0, 'Amount Paid (₹)': 0.0, 'Outstanding Balance (₹)': 1500.0}
                ])
                
        working_fees = st.session_state[f"df_raw_{db_fees_key}"].copy()
        cumulative_outstanding_arrears = 0.0
        
        for i in range(len(working_fees)):
            due_val = clean_numeric_input(working_fees.at[i, 'Total Amount Due (₹)'])
            paid_val = clean_numeric_input(working_fees.at[i, 'Amount Paid (₹)'])
            outstanding_balance = round(due_val - paid_val, 2)
            working_fees.at[i, 'Total Amount Due (₹)'], working_fees.at[i, 'Amount Paid (₹)'], working_fees.at[i, 'Outstanding Balance (₹)'] = due_val, paid_val, outstanding_balance
            cumulative_outstanding_arrears += outstanding_balance

        fees_disabled_rule = not is_admin
        edited_fees = st.data_editor(working_fees, use_container_width=True, disabled=list(working_fees.columns) if fees_disabled_rule else ["Outstanding Balance (₹)"], num_rows="fixed" if fees_disabled_rule else "dynamic", key=f"editor_fees_{db_fees_key}")
        if not st.session_state[f"df_raw_{db_fees_key}"].equals(edited_fees):
            st.session_state[f"df_raw_{db_fees_key}"] = edited_fees
            st.rerun()

        if cumulative_outstanding_arrears > 0:
            st.warning(f"⚠️ ACCOUNT NOTICE: This profile has pending arrears totaling **₹{cumulative_outstanding_arrears}** outstanding.")
        else:
            st.success(f"✅ ACCOUNT CLEAR: All active ledger categories settled.")

        # --- SYSTEM ACTION CONTROL ROW ---
        st.markdown("---")
        save_col, pdf_col = st.columns(2)
        
        if is_parent:
            save_col.warning("🔒 Write permission locked in Parent mode.")
        else:
            if save_col.button("💾 Save Progress Ledger Records to Database", use_container_width=True):
                db.save(db_core_key, edited_core.to_dict(orient='records'))
                db.save(db_elective_key, edited_electives.to_dict(orient='records'))
                if is_admin:
                    db.save(db_fees_key, edited_fees.to_dict(orient='records'))
                st.success("🎉 Success! Permanent scholastic and financial records saved.")
                st.rerun()
            
        try:
            pdf_bytes = generate_report_card_pdf(active_school_name, target_student, class_tier, grading_framework, edited_core, edited_electives, percentage)
            pdf_col.download_button(
                label="📥 Generate & Download Student Report Card PDF",
                data=pdf_bytes,
                file_name=f"Report_Card_{active_tenant}_{class_tier}_{target_student.split(' - ')[1]}.pdf",
                mime="application/pdf",
                use_container_width=True
            )
        except Exception as e:
            pdf_col.error(f"PDF Engine Idle: {str(e)}")

if __name__ == "__main__":
    st.set_page_config(page_title="Nexus Multi-School OS", layout="wide")
    
    if not auth.is_logged_in():
        render_login_portal()
    else:
        show_individual_results_dashboard()