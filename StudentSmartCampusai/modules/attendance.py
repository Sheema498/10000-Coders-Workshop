"""
Attendance module for Student Smart Campus Management System.
Allows marking attendance, calculating attendance percentages using formula
(Present Days / Total Days * 100), displaying circular progress gauge,
and student-wise statistics in sleek dark theme.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, date
from modules.utils import load_json, save_json, log_history

def render_attendance() -> None:
    """Render attendance management, marking interface, and attendance analytics."""
    st.markdown("""
        <div class="page-title">📅 Attendance Management</div>
        <div class="page-subtitle">Track, mark daily attendance and analyze student percentage metrics</div>
    """, unsafe_allow_html=True)

    students = load_json("students.json")
    attendance = load_json("attendance.json")

    if not students:
        st.info("No students enrolled. Please add students first.")
        return

    tab1, tab2, tab3 = st.tabs(["📝 Mark Attendance", "📊 Student Attendance Stats", "📜 Attendance Log"])

    with tab1:
        render_mark_attendance(students, attendance)

    with tab2:
        render_attendance_stats(students, attendance)

    with tab3:
        render_attendance_logs(attendance)

def render_mark_attendance(students: list, attendance: list) -> None:
    """Render interface to mark daily attendance individually or in bulk."""
    st.markdown('<div class="custom-card">', unsafe_allow_html=True)
    st.subheader("Mark Daily Attendance")

    col1, col2 = st.columns([1, 2])

    with col1:
        att_date = st.date_input("Select Date", date.today())
        att_date_str = att_date.strftime("%Y-%m-%d")

    with col2:
        st.info(f"Marking attendance for **{att_date_str}**. Total students enrolled: **{len(students)}**")

    # Filter attendance records already recorded for this date
    existing_map = {a["student_id"]: a["status"] for a in attendance if a.get("date") == att_date_str}

    with st.form("mark_attendance_form"):
        st.markdown("##### Student Roster")
        updated_statuses = {}

        # Render student table form controls
        for idx, student in enumerate(students):
            sid = student["student_id"]
            sname = student["full_name"]
            dept = student["department"]
            current_status = existing_map.get(sid, "Present")

            sc1, sc2, sc3 = st.columns([2, 2, 2])
            with sc1:
                st.write(f"**{sid}** - {sname}")
            with sc2:
                st.caption(f"Dept: {dept}")
            with sc3:
                status_choice = st.radio(
                    f"Status for {sid}",
                    ["Present", "Absent"],
                    index=0 if current_status == "Present" else 1,
                    key=f"att_radio_{sid}",
                    horizontal=True,
                    label_visibility="collapsed"
                )
                updated_statuses[sid] = status_choice

            if idx < len(students) - 1:
                st.divider()

        submitted = st.form_submit_button("💾 Save Attendance Records", use_container_width=True)

        if submitted:
            username = st.session_state.get("username", "Admin")

            # Remove previous records for this date to avoid duplicate entries
            attendance = [a for a in attendance if a.get("date") != att_date_str]

            # Append new records
            for sid, status in updated_statuses.items():
                attendance.append({
                    "date": att_date_str,
                    "student_id": sid,
                    "status": status,
                    "marked_by": username
                })

            if save_json("attendance.json", attendance):
                log_history(username, "Attendance Updated", f"Marked attendance for date {att_date_str}")
                st.success(f"✅ Attendance for date {att_date_str} saved successfully!")
                st.rerun()
            else:
                st.error("Failed to save attendance records.")

    st.markdown('</div>', unsafe_allow_html=True)

def render_attendance_stats(students: list, attendance: list) -> None:
    """Calculate and display circular progress gauges and student-wise attendance percentages."""
    st.markdown('<div class="custom-card">', unsafe_allow_html=True)
    st.subheader("Attendance Percentage Analysis")

    if not attendance:
        st.write("No attendance records logged yet.")
        st.markdown('</div>', unsafe_allow_html=True)
        return

    # Calculate student-wise metrics: Formula = Present Days / Total Days * 100
    df_att = pd.DataFrame(attendance)
    stats = []

    for s in students:
        sid = s["student_id"]
        sname = s["full_name"]
        dept = s["department"]

        s_records = df_att[df_att["student_id"] == sid]
        total_days = len(s_records)
        present_days = len(s_records[s_records["status"] == "Present"])
        absent_days = total_days - present_days

        pct = round((present_days / total_days * 100), 1) if total_days > 0 else 0.0

        stats.append({
            "Student ID": sid,
            "Student Name": sname,
            "Department": dept,
            "Total Days": total_days,
            "Present Days": present_days,
            "Absent Days": absent_days,
            "Attendance %": pct
        })

    df_stats = pd.DataFrame(stats)

    # Top overall circular progress gauge
    total_campus_days = len(attendance)
    total_campus_present = len(df_att[df_att["status"] == "Present"])
    campus_pct = round((total_campus_present / total_campus_days * 100), 1) if total_campus_days > 0 else 0.0

    gc1, gc2 = st.columns([1, 2])

    with gc1:
        # Dark Theme Plotly Circular Gauge Indicator
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=campus_pct,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Campus Attendance Rate", 'font': {'size': 16, 'color': "#F9FAFB"}},
            number={'suffix': "%", 'font': {'color': "#38BDF8", 'size': 32}},
            gauge={
                'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "#9CA3AF"},
                'bar': {'color': "#38BDF8"},
                'bgcolor': "rgba(31, 41, 55, 0.8)",
                'borderwidth': 1,
                'bordercolor': "rgba(255, 255, 255, 0.1)",
                'steps': [
                    {'range': [0, 60], 'color': 'rgba(239, 68, 68, 0.25)'},
                    {'range': [60, 80], 'color': 'rgba(245, 158, 11, 0.25)'},
                    {'range': [80, 100], 'color': 'rgba(16, 185, 129, 0.25)'}
                ]
            }
        ))
        fig_gauge.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=260,
            margin=dict(t=30, b=10, l=20, r=20)
        )
        st.plotly_chart(fig_gauge, use_container_width=True)

    with gc2:
        # Dark Theme Bar Chart of Student-wise Attendance Percentages
        fig_bar = px.bar(
            df_stats,
            x="Student ID",
            y="Attendance %",
            color="Attendance %",
            hover_data=["Student Name", "Department", "Present Days", "Total Days"],
            color_continuous_scale="Turbid",
            text="Attendance %",
            template="plotly_dark"
        )
        fig_bar.update_layout(
            title="Student-wise Attendance Percentage",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=260,
            margin=dict(t=40, b=10, l=10, r=10),
            yaxis=dict(range=[0, 105])
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    st.subheader("Detailed Student Percentage Roster")
    st.dataframe(df_stats, use_container_width=True, hide_index=True)

    st.markdown('</div>', unsafe_allow_html=True)

def render_attendance_logs(attendance: list) -> None:
    """Display history table of recorded attendance entries."""
    st.markdown('<div class="custom-card">', unsafe_allow_html=True)
    st.subheader("Recorded Attendance Log")

    if not attendance:
        st.info("No attendance entries logged yet.")
        st.markdown('</div>', unsafe_allow_html=True)
        return

    df = pd.DataFrame(attendance)
    df = df.sort_values(by="date", ascending=False)
    st.dataframe(df, use_container_width=True, hide_index=True)

    st.markdown('</div>', unsafe_allow_html=True)
