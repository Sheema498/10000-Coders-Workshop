"""
Dashboard module for Student Smart Campus Management System.
Displays high-level KPI cards, live time/date, attendance analytics with dark-themed Plotly charts,
progress bars, and latest announcements & notices feeds.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from modules.utils import load_json

def render_dashboard() -> None:
    """Render the main system dashboard with dark glass metrics, charts, and news feed."""
    username = st.session_state.get("username", "User")
    full_name = st.session_state.get("full_name", username)
    now = datetime.now()

    # Welcome header banner
    st.markdown(f"""
        <div class="custom-card" style="margin-bottom: 1.5rem; background: linear-gradient(135deg, #1E1B4B 0%, #311B92 50%, #4C1D95 100%); color: white; border: 1px solid rgba(167, 139, 250, 0.3);">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 1rem;">
                <div>
                    <h2 style="margin: 0; color: #F9FAFB; font-weight: 800; font-size: 1.8rem;">👋 Welcome back, <span style="color: #38BDF8;">{full_name}</span>!</h2>
                    <p style="margin: 0.35rem 0 0 0; color: #C084FC; font-size: 0.95rem;">Smart Campus Operations & Real-Time Intelligence Portal</p>
                </div>
                <div style="text-align: right; background: rgba(0, 0, 0, 0.35); padding: 0.6rem 1.2rem; border-radius: 14px; border: 1px solid rgba(255, 255, 255, 0.1);">
                    <div style="font-size: 0.85rem; color: #9CA3AF; font-weight: 500;">📅 {now.strftime('%A, %B %d, %Y')}</div>
                    <div style="font-size: 1.15rem; color: #38BDF8; font-weight: 700;">🕒 {now.strftime('%I:%M %p')}</div>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    # Load Database Records
    students = load_json("students.json")
    attendance = load_json("attendance.json")
    announcements = load_json("announcements.json")
    notices = load_json("notices.json")

    total_students = len(students)
    today_str = now.strftime("%Y-%m-%d")

    # Today's Attendance Calculations
    today_attendance = [a for a in attendance if a.get("date") == today_str]
    present_today = sum(1 for a in today_attendance if a.get("status") == "Present")
    absent_today = sum(1 for a in today_attendance if a.get("status") == "Absent")

    # Overall Attendance % Calculation across all recorded attendance entries
    total_records = len(attendance)
    total_present_all = sum(1 for a in attendance if a.get("status") == "Present")
    overall_att_pct = round((total_present_all / total_records * 100), 1) if total_records > 0 else 0.0

    total_announcements = len(announcements)
    total_notices = len(notices)

    # Metric Cards Grid (6 cards with glowing numbers)
    c1, c2, c3, c4, c5, c6 = st.columns(6)

    with c1:
        st.markdown(f"""
            <div class="metric-card" style="border-top: 3px solid #38BDF8;">
                <div class="card-title">👨‍🎓 Total Students</div>
                <div class="card-value" style="color: #38BDF8;">{total_students}</div>
                <div class="card-subtitle" style="color: #9CA3AF;">Enrolled</div>
            </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
            <div class="metric-card" style="border-top: 3px solid #34D399;">
                <div class="card-title">✅ Present Today</div>
                <div class="card-value" style="color: #34D399;">{present_today}</div>
                <div class="card-subtitle" style="color: #34D399;">Marked</div>
            </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
            <div class="metric-card" style="border-top: 3px solid #F87171;">
                <div class="card-title">❌ Absent Today</div>
                <div class="card-value" style="color: #F87171;">{absent_today}</div>
                <div class="card-subtitle" style="color: #F87171;">Marked</div>
            </div>
        """, unsafe_allow_html=True)

    with c4:
        st.markdown(f"""
            <div class="metric-card" style="border-top: 3px solid #818CF8;">
                <div class="card-title">📊 Attendance %</div>
                <div class="card-value" style="color: #818CF8;">{overall_att_pct}%</div>
                <div class="card-subtitle" style="color: #818CF8;">Campus Rate</div>
            </div>
        """, unsafe_allow_html=True)

    with c5:
        st.markdown(f"""
            <div class="metric-card" style="border-top: 3px solid #FBBF24;">
                <div class="card-title">📢 Announcements</div>
                <div class="card-value" style="color: #FBBF24;">{total_announcements}</div>
                <div class="card-subtitle" style="color: #9CA3AF;">Active Feeds</div>
            </div>
        """, unsafe_allow_html=True)

    with c6:
        st.markdown(f"""
            <div class="metric-card" style="border-top: 3px solid #C084FC;">
                <div class="card-title">📌 Notices</div>
                <div class="card-value" style="color: #C084FC;">{total_notices}</div>
                <div class="card-subtitle" style="color: #9CA3AF;">Circulars</div>
            </div>
        """, unsafe_allow_html=True)

    # Progress bar for overall campus attendance
    st.markdown("<div style='margin-top: 0.5rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    st.markdown(f"**Campus Overall Attendance Progress Rate:** `<span style='color:#38BDF8;'>{overall_att_pct}%</span>`", unsafe_allow_html=True)
    st.progress(min(max(float(overall_att_pct) / 100.0, 0.0), 1.0))
    st.markdown("</div>", unsafe_allow_html=True)

    # Visualizations Row
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.markdown('<div class="custom-card">', unsafe_allow_html=True)
        st.subheader("📊 Attendance Overview Today")
        if today_attendance:
            status_counts = pd.DataFrame([
                {"Status": "Present", "Count": present_today},
                {"Status": "Absent", "Count": absent_today}
            ])
            fig_pie = px.pie(
                status_counts,
                names="Status",
                values="Count",
                color="Status",
                color_discrete_map={"Present": "#10B981", "Absent": "#EF4444"},
                hole=0.55,
                template="plotly_dark"
            )
            fig_pie.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(t=20, b=20, l=20, r=20),
                height=300
            )
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("No attendance recorded for today yet.")
        st.markdown('</div>', unsafe_allow_html=True)

    with chart_col2:
        st.markdown('<div class="custom-card">', unsafe_allow_html=True)
        st.subheader("🏫 Department Distribution")
        if students:
            df_students = pd.DataFrame(students)
            dept_counts = df_students["department"].value_counts().reset_index()
            dept_counts.columns = ["Department", "Count"]

            fig_dept = px.bar(
                dept_counts,
                x="Department",
                y="Count",
                color="Department",
                color_discrete_sequence=["#38BDF8", "#818CF8", "#C084FC", "#34D399", "#FBBF24"],
                text="Count",
                template="plotly_dark"
            )
            fig_dept.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(t=20, b=20, l=20, r=20),
                height=300,
                showlegend=False
            )
            st.plotly_chart(fig_dept, use_container_width=True)
        else:
            st.info("No students registered in database yet.")
        st.markdown('</div>', unsafe_allow_html=True)

    # Feeds Row: Latest Announcements & Notices
    feed_col1, feed_col2 = st.columns(2)

    with feed_col1:
        st.markdown('<div class="custom-card">', unsafe_allow_html=True)
        st.subheader("📢 Latest Announcements")
        if announcements:
            for ann in announcements[:3]:
                st.markdown(f"""
                    <div class="feed-card" style="border-left-color: #38BDF8;">
                        <h4 style="color: #38BDF8;">{ann.get('title')}</h4>
                        <p>{ann.get('description')}</p>
                        <div class="feed-meta">
                            <span>🗓️ {ann.get('date')}</span>
                            <span>👤 By {ann.get('author', 'Admin')}</span>
                        </div>
                    </div>
                """, unsafe_allow_html=True)
        else:
            st.write("No announcements available.")
        st.markdown('</div>', unsafe_allow_html=True)

    with feed_col2:
        st.markdown('<div class="custom-card">', unsafe_allow_html=True)
        st.subheader("📌 Latest Notices")
        if notices:
            for noti in notices[:3]:
                cat = noti.get('category', 'General')
                st.markdown(f"""
                    <div class="feed-card" style="border-left-color: #C084FC;">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <h4 style="color: #C084FC;">{noti.get('title')}</h4>
                            <span class="badge-category">{cat}</span>
                        </div>
                        <p>{noti.get('description')}</p>
                        <div class="feed-meta">
                            <span>🗓️ {noti.get('date')}</span>
                            <span>👤 By {noti.get('author', 'Admin')}</span>
                        </div>
                    </div>
                """, unsafe_allow_html=True)
        else:
            st.write("No notices available.")
        st.markdown('</div>', unsafe_allow_html=True)
