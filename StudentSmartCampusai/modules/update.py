"""
Update student module for Student Smart Campus System.
Allows searching student records by Student ID, modifying fields,
persisting updates to JSON database, and recording audit logs.
"""

import streamlit as st
from modules.utils import (
    load_json,
    save_json,
    validate_email,
    validate_phone,
    log_history
)
from modules.student import DEPARTMENTS, SEMESTERS

def render_update_student() -> None:
    """Render the student record update interface."""
    st.markdown("""
        <div class="page-title">✏️ Update Student Record</div>
        <div class="page-subtitle">Search by Student ID and modify student details</div>
    """, unsafe_allow_html=True)

    students = load_json("students.json")

    if not students:
        st.info("No students found in the database. Please add a student first.")
        return

    st.markdown('<div class="custom-card">', unsafe_allow_html=True)

    # Search bar & dropdown
    student_ids = [s.get("student_id") for s in students if s.get("student_id")]
    search_id = st.selectbox("Select or Search Student ID:", options=[""] + student_ids)

    if not search_id:
        st.write("Please select a Student ID from the dropdown above to view and edit details.")
        st.markdown('</div>', unsafe_allow_html=True)
        return

    target_student = next((s for s in students if s.get("student_id") == search_id), None)

    if not target_student:
        st.error(f"Student with ID '{search_id}' not found.")
        st.markdown('</div>', unsafe_allow_html=True)
        return

    st.divider()

    with st.form("update_student_form"):
        st.markdown(f"### Editing Record for **{target_student.get('student_id')}**")

        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input("Full Name", value=target_student.get("full_name", ""))
            email = st.text_input("Email Address", value=target_student.get("email", ""))
            phone = st.text_input("Phone Number", value=target_student.get("phone", ""))

        with col2:
            current_dept = target_student.get("department", DEPARTMENTS[0])
            dept_idx = DEPARTMENTS.index(current_dept) if current_dept in DEPARTMENTS else 0
            department = st.selectbox("Department", DEPARTMENTS, index=dept_idx)

            current_sem = target_student.get("semester", SEMESTERS[0])
            sem_idx = SEMESTERS.index(current_sem) if current_sem in SEMESTERS else 0
            semester = st.selectbox("Semester", SEMESTERS, index=sem_idx)

            address = st.text_area("Address", value=target_student.get("address", ""), height=68)

        submitted = st.form_submit_button("💾 Save Updated Changes", use_container_width=True)

        if submitted:
            name_clean = name.strip()
            email_clean = email.strip()
            phone_clean = phone.strip()

            if not name_clean or not email_clean or not phone_clean:
                st.error("Name, Email, and Phone fields cannot be empty.")
                return

            if not validate_email(email_clean):
                st.error("Invalid Email address format.")
                return

            if not validate_phone(phone_clean):
                st.error("Invalid Phone number format.")
                return

            # Check if email belongs to another student
            for s in students:
                if s.get("student_id") != search_id and s.get("email", "").lower() == email_clean.lower():
                    st.error(f"Email '{email_clean}' is already used by another student ({s.get('student_id')}).")
                    return

            # Apply updates
            target_student["full_name"] = name_clean
            target_student["email"] = email_clean
            target_student["phone"] = phone_clean
            target_student["department"] = department
            target_student["semester"] = semester
            target_student["address"] = address.strip()

            if save_json("students.json", students):
                username = st.session_state.get("username", "Admin")
                log_history(username, "Student Updated", f"Updated details for Student ID {search_id}")
                st.success(f"✅ Student record for {search_id} successfully updated!")
            else:
                st.error("Failed to update student record in JSON database.")

    st.markdown('</div>', unsafe_allow_html=True)
