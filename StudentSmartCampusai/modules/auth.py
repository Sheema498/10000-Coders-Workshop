"""
Authentication module for Student Smart Campus Management System.
Provides login, registration, password hashing, validation, and session management.
"""

import streamlit as st
from modules.utils import (
    load_json,
    save_json,
    hash_password,
    validate_email,
    log_history
)

def render_auth_page() -> None:
    """Render the dual-tab Login and Register authentication interface in sleek dark glass style."""
    st.markdown("""
        <div style="text-align: center; margin-bottom: 2rem; padding-top: 1rem;">
            <h1 style="font-weight: 800; font-size: 2.4rem; background: linear-gradient(135deg, #60A5FA 0%, #A78BFA 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">🎓 Student Smart Campus</h1>
            <p style="color: #9CA3AF; font-size: 1.05rem;">Secure Access & Operations Control Portal</p>
        </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        st.markdown('<div class="custom-card">', unsafe_allow_html=True)
        tab_login, tab_register = st.tabs(["🔒 Login", "📝 Register User"])

        with tab_login:
            render_login_form()

        with tab_register:
            render_register_form()
        st.markdown('</div>', unsafe_allow_html=True)

def render_login_form() -> None:
    """Render the user login form."""
    st.subheader("Account Login")
    with st.form("login_form", clear_on_submit=False):
        username = st.text_input("Username", placeholder="Enter your username")
        password = st.text_input("Password", type="password", placeholder="Enter your password")
        submitted = st.form_submit_button("Sign In 🚀", use_container_width=True)

        if submitted:
            if not username or not password:
                st.error("Please enter both username and password.")
                return

            users = load_json("users.json")
            user_found = None
            hashed_input = hash_password(password)

            for user in users:
                if user.get("username", "").lower() == username.strip().lower():
                    if user.get("password_hash") == hashed_input:
                        user_found = user
                    break

            if user_found:
                st.session_state["authenticated"] = True
                st.session_state["username"] = user_found["username"]
                st.session_state["full_name"] = user_found.get("full_name", user_found["username"])
                st.session_state["current_page"] = "Dashboard"

                log_history(user_found["username"], "Login", "User successfully authenticated")
                st.success(f"Welcome back, {st.session_state['full_name']}!")
                st.rerun()
            else:
                st.error("Invalid username or password.")

def render_register_form() -> None:
    """Render the registration form with strict input validations."""
    st.subheader("Create New Account")
    with st.form("register_form", clear_on_submit=True):
        full_name = st.text_input("Full Name *", placeholder="e.g. Dr. Rajesh Kumar")
        username = st.text_input("Username *", placeholder="Choose unique username")
        email = st.text_input("Email Address *", placeholder="e.g. rajesh@campus.edu")
        password = st.text_input("Password *", type="password", placeholder="Minimum 8 characters")
        confirm_password = st.text_input("Confirm Password *", type="password", placeholder="Re-enter password")

        submitted = st.form_submit_button("Register Account ✨", use_container_width=True)

        if submitted:
            # Validations
            if not full_name or not username or not email or not password or not confirm_password:
                st.error("All fields marked with * are required.")
                return

            username = username.strip()
            email = email.strip()

            if len(password) < 8:
                st.error("Password must be at least 8 characters long.")
                return

            if password != confirm_password:
                st.error("Passwords do not match.")
                return

            if not validate_email(email):
                st.error("Please enter a valid email address.")
                return

            users = load_json("users.json")

            # Check unique username and email
            for u in users:
                if u.get("username", "").lower() == username.lower():
                    st.error(f"Username '{username}' is already taken.")
                    return
                if u.get("email", "").lower() == email.lower():
                    st.error(f"Email '{email}' is already registered.")
                    return

            # Register user
            new_user = {
                "full_name": full_name.strip(),
                "username": username,
                "email": email,
                "password_hash": hash_password(password),
                "created_at": st.session_state.get("now_str", "")
            }

            users.append(new_user)
            if save_json("users.json", users):
                log_history(username, "User Registered", f"Account created for {full_name}")
                st.success("Registration successful! You can now log in.")
            else:
                st.error("Failed to save user account. Please try again.")

def logout_user() -> None:
    """Clear user session state and log out."""
    username = st.session_state.get("username", "Unknown")
    log_history(username, "Logout", "User logged out of session")

    # Clear relevant session keys
    keys_to_clear = ["authenticated", "username", "full_name", "current_page"]
    for k in keys_to_clear:
        if k in st.session_state:
            del st.session_state[k]

    st.rerun()
