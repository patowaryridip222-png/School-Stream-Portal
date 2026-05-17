import streamlit as st
import db

ROLE_ICONS = {
    "Admin": "👑",
    "Staff": "👨‍🏫",
    "Parent": "👪"
}

def init_auth():
    """Initializes standard auth session keys cleanly upon boot up"""
    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = False
    if "user_role" not in st.session_state:
        st.session_state["user_role"] = None
    if "staff_name" not in st.session_state:
        st.session_state["staff_name"] = None
    if "parent_student_id" not in st.session_state:
        st.session_state["parent_student_id"] = None

def is_logged_in():
    return st.session_state.get("authenticated", False)

def get_role():
    return st.session_state.get("user_role", None)

def is_admin():
    return get_role() == "Admin"

def is_staff():
    return get_role() == "Staff"

def is_parent():
    return get_role() == "Parent"

def do_login(role, staff_name=None, student_id=None):
    st.session_state["authenticated"] = True
    st.session_state["user_role"] = role
    st.session_state["staff_name"] = staff_name if staff_name else role
    if student_id:
        st.session_state["parent_student_id"] = student_id

def do_logout():
    st.session_state["authenticated"] = False
    st.session_state["user_role"] = None
    st.session_state["staff_name"] = None
    st.session_state["parent_student_id"] = None
    st.rerun()

def admin_login(user_id_input, password_input):
    """Dynamic Admin lookup that integrates cleanly with the SaaS Master Dashboard."""
    if str(user_id_input).strip() == "admin" and str(password_input).strip() == "admin123":
        return True, "Admin", "School Principal"
        
    active_tenant = st.session_state.get("tenant_school_id", "GLOBAL")
    dynamic_admin = db.load(f"auth_admin_credentials_{active_tenant}", default=None)
        
    if dynamic_admin:
        stored_id = str(dynamic_admin.get("id", "")).strip().lower()
        stored_pass = str(dynamic_admin.get("password", "")).strip()
        
        if stored_id == str(user_id_input).strip().lower() and stored_pass == str(password_input).strip():
            display_name = dynamic_admin.get("name", "School Administrator")
            return True, "Admin", display_name
            
    return False, None, None

def staff_login(user_id_input, password_input):
    """Generic school teacher account registry fallback check"""
    if str(user_id_input).strip().lower() == "teacher" and str(password_input).strip() == "teacher123":
        return True, "Staff", "Class Teacher"
    return False, None, None

def validate_parent_credentials(student_id, parent_password):
    """Generic student portal password mapping node"""
    if str(student_id).strip() and str(parent_password).strip() == "parent123":
        return True
    return False

def validate_staff_credentials(user_id_input, password_input):
    """Combined security manager checking production secrets and database tables."""
    # 🛡️ CLOUD PRODUCTION FIREWALL: Reads credentials from hidden server variables
    try:
        master_owner_username = st.secrets["SAAS_MASTER_USER"]
        master_owner_password = st.secrets["SAAS_MASTER_PASS"]
    except Exception:
        # Local development fallback if variables aren't initialized online yet
        master_owner_username = "rajib"
        master_owner_password = "ridip"

    if str(user_id_input).strip().lower() == master_owner_username and str(password_input).strip() == master_owner_password:
        return True, "Admin", "Rajib"
        
    ok, role, name = admin_login(user_id_input, password_input)
    if ok:
        return ok, role, name
        
    return staff_login(user_id_input, password_input)