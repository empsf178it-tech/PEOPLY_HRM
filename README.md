# PEOPLY — Premium Human Resource Management System

**People. Work. Growth.**

PEOPLY is a full-stack enterprise Human Resource Management System (HRMS) built with **Django**, **Django REST Framework**, **MySQL**, and a clean separated **HTML5 / CSS3 / Vanilla ES6 / Bootstrap 5 / Chart.js / Lucide Icons** frontend.

## Key Modules
1. **Authentication & RBAC** — JWT authentication, password reset/change, 4 roles (Super Admin, HR Admin, Manager, Employee).
2. **Role-Based Dashboards** — Live database analytics for Admin/HR, Manager, and Employee.
3. **Employee Management** — Directory, onboarding/offboarding, profile tabs, photo upload, bank & emergency details.
4. **Departments & Designations** — Organizational hierarchy, department heads, employee counts.
5. **Attendance Management** — Check-in/out, breaks, late/early/overtime rules, corrections, calendar.
6. **Leave Management** — Configurable leave types, balances, multi-level Employee → Manager → HR approval workflow.
7. **Shifts & Holidays** — Shift scheduling, weekly offs, company holiday calendar.
8. **Payroll Management** — Salary structures, Indian statutory components (PF, ESI, PT, TDS), payroll processing, PDF payslips.
9. **Recruitment** — Job openings, candidate pipeline, interviews, one-click employee conversion.
10. **Performance Management** — Goals, KPIs, manager feedback, ratings & review history.
11. **Document Management** — Categorized employee documents, expiry tracking, secure downloads.
12. **Notifications & Announcements** — In-app notifications, read/unread state, company announcements.
13. **Reports & Analytics** — Interactive Chart.js reports with PDF & Excel exports.
14. **Settings** — Company profile, working hours, attendance/leave/payroll policies, roles & permissions, Light/Dark theme.

## Quick Start
1. Copy `.env.example` to `.env` and configure MySQL credentials.
2. Create MySQL database: `CREATE DATABASE peoply_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;`
3. Activate venv & install dependencies:
   ```powershell
   .\backend\.venv\Scripts\Activate.ps1
   pip install -r backend\requirements.txt
   ```
4. Run migrations and seed demo data:
   ```powershell
   cd backend
   python manage.py migrate
   python manage.py seed_data
   python manage.py runserver
   ```
5. Serve `frontend/` (e.g., `python -m http.server 5500 -d frontend`) or open via Django/local server and navigate to `http://127.0.0.1:5500/auth/login.html`.

