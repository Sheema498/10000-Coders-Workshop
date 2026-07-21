"""
Student management module for Student Smart Campus System.
Handles enrollment of new students with strict validation, unique ID checks,
and audit logging.
"""

import streamlit as st
from datetime import datetime
from modules.utils import (
    load_json,
    save_json,
    validate_email,
    validate_phone,
    validate_student_id,
    log_history
)

DEPARTMENTS = [
    "Computer Science & Engineering",
    "Information Technology",
    "Electronics & Communication",
    "Electrical Engineering",
    "Mechanical Engineering",
    "Civil Engineering",
    "Business Administration"
]

YEARS = ["1st Year", "2nd Year", "3rd Year", "4th Year"]
SEMESTERS = [f"Semester {i}" for i in range(1, 9)]
GENDERS = ["Male", "Female", "Other"]

def render_add_student() -> None:
    """Render the student registration/enrollment form."""
    st.markdown("""
        <div class="page-title">➕ Add New Student</div>
        <div class="page-subtitle">Register new student record into campus database</div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="custom-card">', unsafe_allow_html=True)

    # Reset form state if requested
    if "reset_student_form" in st.session_state and st.session_state["reset_student_form"]:
        for k in ["sid", "sname", "sgender", "sdept", "syear", "ssem", "semail", "sphone", "saddr"]:
            if k in st.session_state:
                del st.session_state[k]
        st.session_state["reset_student_form"] = False

    with st.form("add_student_form", clear_on_submit=False):
        c1, c2 = st.columns(2)

        with c1:
            student_id = st.text_input("Student ID *", key="sid", placeholder="e.g. STU1005")
            full_name = st.text_input("Full Name *", key="sname", placeholder="e.g. Rahul Sharma")
            gender = st.selectbox("Gender *", GENDERS, key="sgender")
            department = st.selectbox("Department *", DEPARTMENTS, key="sdept")
            year = st.selectbox("Year *", YEARS, key="syear")

        with c2:
            semester = st.selectbox("Semester *", SEMESTERS, key="ssem")
            email = st.text_input("Email Address *", key="semail", placeholder="e.g. rahul@campus.edu")
            phone = st.text_input("Phone Number *", key="sphone", placeholder="e.g. +91 9876543210")
            address = st.text_area("Address", key="saddr", placeholder="Residential / Hostel Address", height=108)

        col_b1, col_b2 = st.columns([1, 1])

        with col_b1:
            submitted = st.form_submit_button("💾 Save Student Record", use_container_width=True)

        with col_b2:
            reset_clicked = st.form_submit_button("🔄 Reset Form", use_container_width=True)

        if reset_clicked:
            st.session_state["reset_student_form"] = True
            st.rerun()

        if submitted:
            # Field checks
            if not student_id or not full_name or not email or not phone:
                st.error("Please fill in all mandatory fields marked with *.")
                return

            sid_clean = student_id.strip()
            name_clean = full_name.strip()
            email_clean = email.strip()
            phone_clean = phone.strip()

            # Validations
            if not validate_student_id(sid_clean):
                st.error("Invalid Student ID format. Use 3-20 alphanumeric characters or hyphens.")
                return

            if not validate_email(email_clean):
                st.error("Invalid Email address format.")
                return

            if not validate_phone(phone_clean):
                st.error("Invalid Phone number format.")
                return

            students = load_json("students.json")

            # Check for duplicate student_id or email
            for s in students:
                if s.get("student_id", "").lower() == sid_clean.lower():
                    st.error(f"Student ID '{sid_clean}' already exists in database.")
                    return
                if s.get("email", "").lower() == email_clean.lower():
                    st.error(f"Email '{email_clean}' is already assigned to another student.")
                    return

            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            new_student = {
                "student_id": sid_clean,
                "full_name": name_clean,
                "gender": gender,
                "department": department,
                "year": year,
                "semester": semester,
                "email": email_clean,
                "phone": phone_clean,
                "address": address.strip(),
                "created_at": now_str
            }

            students.append(new_student)
            if save_json("students.json", students):
                username = st.session_state.get("username", "Admin")
                log_history(username, "Student Added", f"Added student ID {sid_clean} ({name_clean})")
                st.success(f"✅ Student '{name_clean}' (ID: {sid_clean}) successfully registered!")
            else:
                st.error("Failed to save student record to JSON database.")

    st.markdown('</div>', unsafe_allow_html=True)
