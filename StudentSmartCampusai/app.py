"""
Student Smart Campus Management System - Main Entry Point (app.py)
Python 3.11+ | Streamlit | JSON Database | Render Ready
"""

import os
import streamlit as st
from datetime import datetime

# Streamlit Page Configuration - Must be the first Streamlit command
st.set_page_config(
    page_title="Student Smart Campus",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

from modules.utils import ensure_db_files
from modules.auth import render_auth_page, logout_user
from modules.dashboard import render_dashboard
from modules.student import render_add_student
from modules.update import render_update_student
from modules.attendance import render_attendance
from modules.announcement import render_announcement
from modules.notice import render_notice
from modules.history import render_history

# Option Menu fallback import safety
try:
    from streamlit_option_menu import option_menu
    HAS_OPTION_MENU = True
except ImportError:
    HAS_OPTION_MENU = False

def load_custom_css() -> None:
    """Inject custom CSS stylesheet."""
    css_path = os.path.join(os.path.dirname(__file__), "styles", "style.css")
    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

def main() -> None:
    """Main Application Entry Point."""
    # Ensure database JSON schema integrity
    ensure_db_files()

    # Apply custom design system styling
    load_custom_css()

    # Session State Initialization
    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = False

    if "current_page" not in st.session_state:
        st.session_state["current_page"] = "Dashboard"

    st.session_state["now_str"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # If user is not authenticated, render Login/Registration portal
    if not st.session_state["authenticated"]:
        render_auth_page()
        return

    # Render Sidebar Brand Header
    with st.sidebar:
        logo_path = os.path.join(os.path.dirname(__file__), "assets", "logo.png")
        if os.path.exists(logo_path):
            st.image(logo_path, width=80)

        st.markdown("""
            <div class="sidebar-header">
                <h2>Smart Campus</h2>
                <span style="font-size: 0.8rem; color: #DBEAFE;">Management System</span>
            </div>
        """, unsafe_allow_html=True)

        # Sidebar Navigation Menu
        menu_options = [
            "Dashboard",
            "Add Student",
            "Attendance",
            "History",
            "Update Student",
            "Announcements",
            "Notices",
            "Logout"
        ]

        menu_icons = [
            "speedometer2",
            "person-plus-fill",
            "calendar-check-fill",
            "clock-history",
            "pencil-square",
            "megaphone-fill",
            "pin-angle-fill",
            "box-arrow-right"
        ]

        if HAS_OPTION_MENU:
            selected_page = option_menu(
                menu_title="Main Menu",
                options=menu_options,
                icons=menu_icons,
                menu_icon="cast",
                default_index=menu_options.index(st.session_state["current_page"])
                if st.session_state["current_page"] in menu_options else 0,
                styles={
                    "container": {"padding": "5!important", "background-color": "transparent"},
                    "icon": {"color": "#DBEAFE", "font-size": "16px"},
                    "nav-link": {
                        "font-size": "14px",
                        "text-align": "left",
                        "margin": "4px",
                        "border-radius": "8px",
                        "color": "#FFFFFF",
                        "--hover-color": "rgba(255, 255, 255, 0.15)"
                    },
                    "nav-link-selected": {
                        "background-color": "#FFFFFF",
                        "color": "#1E3A8A",
                        "font-weight": "bold"
                    }
                }
            )
        else:
            selected_page = st.radio("Navigation Menu", menu_options)

        st.session_state["current_page"] = selected_page

        # User session footer in sidebar
        st.markdown("<div style='margin-top: 2rem;'></div>", unsafe_allow_html=True)
        st.info(f"Logged in as: **{st.session_state.get('username', 'User')}**")

    # Router logic for selected page
    current_page = st.session_state["current_page"]

    if current_page == "Dashboard":
        render_dashboard()
    elif current_page == "Add Student":
        render_add_student()
    elif current_page == "Attendance":
        render_attendance()
    elif current_page == "History":
        render_history()
    elif current_page == "Update Student":
        render_update_student()
    elif current_page == "Announcements":
        render_announcement()
    elif current_page == "Notices":
        render_notice()
    elif current_page == "Logout":
        logout_user()

if __name__ == "__main__":
    main()
