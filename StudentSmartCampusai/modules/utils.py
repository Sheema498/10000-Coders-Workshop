"""
Utility functions for Student Smart Campus Management System.
Handles JSON database read/write with error resilience, input validation,
password hashing, and audit history logging.
"""

import os
import json
import re
import hashlib
from datetime import datetime
from typing import Any, List, Dict

DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "database")

# Ensure database directory exists
os.makedirs(DB_DIR, exist_ok=True)

DEFAULT_FILES = {
    "users.json": [
        {
            "full_name": "System Administrator",
            "username": "admin",
            "email": "admin@campus.edu",
            "password_hash": "240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9",
            "created_at": "2026-07-21 10:00:00"
        }
    ],
    "students.json": [],
    "attendance.json": [],
    "announcements.json": [],
    "notices.json": [],
    "history.json": []
}

def get_db_path(filename: str) -> str:
    """Return absolute path for a database JSON file."""
    return os.path.join(DB_DIR, filename)

def load_json(filename: str) -> List[Dict[str, Any]]:
    """
    Safely load data from a JSON database file.
    Handles missing, empty, or corrupted JSON files gracefully without crashing.
    """
    filepath = get_db_path(filename)
    default_data = DEFAULT_FILES.get(filename, [])

    if not os.path.exists(filepath):
        save_json(filename, default_data)
        return default_data

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                save_json(filename, default_data)
                return default_data
            data = json.loads(content)
            if not isinstance(data, list):
                save_json(filename, default_data)
                return default_data
            return data
    except (json.JSONDecodeError, OSError, IOError):
        # Auto-heal corrupted file
        save_json(filename, default_data)
        return default_data

def save_json(filename: str, data: List[Dict[str, Any]]) -> bool:
    """
    Safely save data to a JSON database file atomically.
    """
    filepath = get_db_path(filename)
    temp_path = f"{filepath}.tmp"
    try:
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(temp_path, filepath)
        return True
    except (OSError, IOError):
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass
        return False

def ensure_db_files() -> None:
    """Verify all database files exist and are valid."""
    for filename in DEFAULT_FILES.keys():
        load_json(filename)

def hash_password(password: str) -> str:
    """Hash password using SHA-256."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def validate_email(email: str) -> bool:
    """Validate email format using regex."""
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return bool(re.match(pattern, email.strip()))

def validate_phone(phone: str) -> bool:
    """Validate phone number format (digits, spaces, hyphens, plus sign, 8-15 chars)."""
    cleaned = re.sub(r"[\s\-\+\(\)]", "", phone.strip())
    return cleaned.isdigit() and 8 <= len(cleaned) <= 15

def validate_student_id(student_id: str) -> bool:
    """Validate Student ID format (alphanumeric, 3-20 chars)."""
    sid = student_id.strip()
    return bool(re.match(r"^[A-Za-z0-9\-_]{3,20}$", sid))

def log_history(user: str, action: str, details: str = "") -> None:
    """Log an audit action into history.json."""
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    history = load_json("history.json")
    history.insert(0, {
        "timestamp": now_str,
        "user": user or "System",
        "action": action,
        "details": details
    })
    save_json("history.json", history)
