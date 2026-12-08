# PEOPLY — Architecture, API & Deployment Guide

## 1. Architecture Overview
- **Frontend**: Separated static web application (`frontend/`) built with HTML5, CSS3, Vanilla ES6, Bootstrap 5, Chart.js 4, and Lucide Icons.
- **Backend**: Django 5.2 + Django REST Framework + SimpleJWT (`backend/`), organized into 11 modular apps under `backend/apps/`.
- **Database**: MySQL 8+ (`utf8mb4_unicode_ci`) via `PyMySQL`.

## 2. REST API Endpoints (`/api/v1/`)
- **Auth & Accounts**: `/auth/login/`, `/auth/logout/`, `/auth/token/refresh/`, `/auth/me/`, `/auth/change-password/`, `/auth/forgot-password/`, `/auth/reset-password/`, `/auth/users/`, `/auth/roles/`, `/auth/settings/`, `/auth/audit-logs/`
- **Organization**: `/departments/list/`, `/departments/designations/`, `/departments/shifts/`, `/departments/holidays/`
- **Employees**: `/employees/`, `/employees/{id}/onboard/`, `/employees/{id}/offboard/`
- **Attendance**: `/attendance/logs/`, `/attendance/logs/today/`, `/attendance/logs/check_in/`, `/attendance/logs/check_out/`, `/attendance/logs/toggle_break/`, `/attendance/corrections/`, `/attendance/corrections/{id}/review/`
- **Leaves**: `/leaves/types/`, `/leaves/balances/`, `/leaves/requests/`, `/leaves/requests/{id}/approve/`, `/leaves/requests/{id}/reject/`, `/leaves/requests/{id}/cancel/`
- **Payroll**: `/payroll/structures/`, `/payroll/records/`, `/payroll/records/process_payroll/`, `/payroll/records/{id}/mark_paid/`, `/payroll/records/{id}/download_payslip/`, `/payroll/payslips/`
- **Recruitment**: `/recruitment/jobs/`, `/recruitment/candidates/`, `/recruitment/candidates/{id}/convert_to_employee/`, `/recruitment/interviews/`
- **Performance**: `/performance/goals/`, `/performance/reviews/`
- **Documents**: `/documents/`, `/documents/{id}/download/`
- **Notifications**: `/notifications/items/`, `/notifications/items/mark_all_read/`, `/notifications/announcements/`
- **Reports**: `/reports/dashboard/`, `/reports/summary/`, `/reports/export/?type=...&format=pdf|excel`

## 3. Production Deployment Checklist
1. Set `DEBUG=False`, a strong `SECRET_KEY`, and exact `ALLOWED_HOSTS` & `CORS_ALLOWED_ORIGINS` in `.env`.
2. Configure MySQL credentials in `.env` and run `database/mysql_setup.sql`.
3. Run `python manage.py migrate` and `python manage.py collectstatic`.
4. Serve Django with Gunicorn/Uvicorn behind Nginx over HTTPS (TLS).
5. Schedule `database/backup_peoply.ps1` (or `mysqldump` cron) daily.

