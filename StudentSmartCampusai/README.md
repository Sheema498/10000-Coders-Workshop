# 🎓 Student Smart Campus Management System

A production-ready, modular, responsive **Student Smart Campus Management System** built with **Python 3.11+**, **Streamlit**, custom **CSS design system**, and a resilient **JSON Database**. Directly deployable on **Render**.

---

## 🌟 Key Features

* **🔒 Secure Authentication System**
  * Hashed Passwords using SHA-256 algorithm.
  * User Registration with field validation (unique username & email, minimum 8 characters password).
  * Session State management ensuring unauthorized users cannot access system pages.
  * Direct login with built-in credentials or custom created admin/user accounts.

* **📊 Interactive Dashboard**
  * Real-time metrics: Total Students, Present Today, Absent Today, Attendance Percentage, Total Announcements, Total Notices.
  * Live Time & Date greeting card.
  * Plotly interactive visualizations: Today's Attendance breakdown, Department distribution, Gender ratio.
  * Campus Attendance progress bar rate.
  * Latest Announcements & Notices quick news feeds.

* **👨‍🎓 Student Management**
  * **Add Student**: Enrolls new students with validation (Unique Student ID, Email format, Phone number format).
  * **Update Student**: Search student by Student ID, edit pre-populated details, save to JSON, and record updates in history log.

* **📅 Attendance System**
  * Daily attendance marking interface (Present / Absent status per student).
  * Auto-calculated Attendance Percentage: `(Present Days / Total Days) * 100`.
  * Circular progress indicator gauge and student-wise attendance comparison charts.
  * Detailed student percentage roster table.

* **📢 Announcements & 📌 Notices**
  * Create, Edit, Search, and Delete announcements.
  * Post categorized official notices (Academic, Examination, Holiday, Placement, Events).
  * Filter notices by category and search keywords.

* **📜 System Audit History**
  * Auto-logs events: Student Added, Student Updated, Login, Logout, Attendance Updated, Announcement Added, Notice Added.
  * Filter, search, sort (Newest/Oldest), and clear history log.

* **💾 Safe JSON Database Engine**
  * No SQLite, MySQL, or MongoDB dependency.
  * Auto-healing engine: Auto-creates missing files, safely handles empty or corrupted JSON files without crashing.

---

## 📁 Folder Structure

```
StudentSmartCampus/
│── app.py                 # Main Streamlit application router & entry point
│── requirements.txt       # Dependencies for execution and deployment
│── render.yaml            # Render Web Service deployment configuration
│── README.md              # Project documentation
│── .gitignore             # Git ignore configuration
│
├── assets/                # Media assets
│     logo.png
│     background.jpg
│
├── database/              # JSON Database Storage
│     users.json
│     students.json
│     attendance.json
│     announcements.json
│     notices.json
│     history.json
│
├── modules/               # Core Application Logic & Views
│     auth.py              # Login, Register & Session logic
│     dashboard.py         # Dashboard metrics & Plotly charts
│     student.py           # Add student registration form
│     update.py            # Search & update student record
│     attendance.py       # Mark attendance & percentage analytics
│     announcement.py       # Announcements CRUD & cards
│     notice.py            # Categorized notices CRUD
│     history.py           # Audit history logger & table view
│     utils.py             # JSON persistence engine & validators
│
├── styles/                # CSS Theme
│     style.css            # Custom glassmorphism CSS design system
│
└── pages/                 # Streamlit Multi-Page Wrappers
      Dashboard.py
      Add_Student.py
      Attendance.py
      History.py
      Update.py
      Announcement.py
      Notice.py
      Logout.py
```

---

## 🚀 Getting Started (Run Locally)

### Prerequisites
* Python 3.11 or higher
* Git

### Step-by-Step Installation

1. **Clone the Repository**
   ```bash
   git clone https://github.com/your-username/student-smart-campus.git
   cd student-smart-campus
   ```

2. **Create Virtual Environment (Optional but Recommended)**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Launch Application**
   ```bash
   streamlit run app.py
   ```

5. Access the app in your browser at `http://localhost:8501`.

### Default Login Credentials
* **Username**: `admin`
* **Password**: `admin123`
*(Or register a new account on the Registration tab)*

---

## 🌐 Deploying on Render

This project includes a native `render.yaml` blueprint for direct Render deployment:

1. Push your repository to **GitHub**.
2. Log in to [Render](https://render.com/).
3. Click **New +** -> **Blueprints**.
4. Connect your GitHub repository.
5. Render will automatically detect `render.yaml`, run `pip install -r requirements.txt`, and start the app with:
   ```bash
   streamlit run app.py --server.port=$PORT --server.address=0.0.0.0
   ```
6. Click **Apply** to deploy your live campus system.

---

## 🛠️ Technology Stack

* **Frontend**: Streamlit, Custom CSS (Glassmorphism & Blue/White palette), Streamlit Option Menu, Streamlit Extras.
* **Backend**: Python 3.11+, SHA-256 Hashing, Regex Validation.
* **Charts**: Plotly Express & Plotly Graph Objects.
* **Database**: JSON Files with atomic writes & fault-tolerant load wrappers.
* **Deployment**: Render Web Service, GitHub.
