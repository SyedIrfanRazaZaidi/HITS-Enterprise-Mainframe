# 🏛️ H.I.T.S. Enterprise Mainframe - v1.0

**Course:** Database Management System  
**Instructor:** Sir Zafar Qasim  
**University:** NED University of Engineering & Technology (NEDUET)  

### The Board of Directors (H.I.T.S.)
* **[H]** Hamdan Ahmed Siddiqui (CS-129) - Lead Product Architect
* **[I]** Syed Irfan Raza (CS-118) - Chief Executive Officer
* **[T]** M. Taha Siddiqui (CS-122) - Chief Operations Officer
* **[S]** Syed Shaheer Sohail (CS-135) - Chief Technology Officer

---

## 📖 Project Overview
**H.I.T.S. (Higher Education Information & Tracking System)** is a unified multi-tenant SaaS platform designed to centralize university operations including admissions, attendance, and grading. The system uses a **3rd Normal Form (3NF) relational database** to eliminate data redundancy and fragmentation, completely replacing siloed institutional paperwork.

---

## ⚙️ Technology Stack
* **Backend Framework:** Python / Flask
* **Database:** SQLite with SQLAlchemy ORM
* **Security & Auth:** Flask-Login, PBKDF2:SHA256 Cryptographic Hashing (Werkzeug)
* **Frontend:** HTML5, Bootstrap 5, CSS3, Jinja2 Rendering Engine
* **Architecture:** Model-View-Controller (MVC)

---

## 🚀 Core Features
* **Algorithmic Auto-CGPA Generation:** Instantly converts raw scores to standard GPA points.
* **Hierarchical Data Isolation:** Strict departmental subsets (Major -> Year -> Section).
* **Digital Ledger & Transcript Generation:** Secure, read-only academic standings for students.
* **Live CRUD Operations:** Asynchronous-style database updates via non-destructive Bootstrap Modals.
* **CSV Enterprise Data Export:** One-click generation of the centralized registry into an Excel-ready report.

---

## 💻 Local Execution Instructions

For Windows users, a custom Batch script is included for a one-click launch.

1. Clone this repository to your local machine:
   ```bash
   git clone [https://github.com/yourusername/HITS-Enterprise-Mainframe.git](https://github.com/yourusername/HITS-Enterprise-Mainframe.git)
