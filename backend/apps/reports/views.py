from datetime import timedelta
from io import BytesIO
from django.db.models import Avg, Count, Q, Sum
from django.http import HttpResponse
from django.utils import timezone
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import AuditLog, Role
from apps.accounts.permissions import IsManagerOrAbove, get_user_role
from apps.attendance.models import Attendance
from apps.departments.models import Department, Holiday
from apps.employees.models import Employee
from apps.leaves.models import LeaveBalance, LeaveRequest
from apps.notifications.models import Announcement, Notification
from apps.payroll.models import PayrollRecord
from apps.performance.models import PerformanceReview
from apps.recruitment.models import Candidate, JobOpening


class DashboardStatsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        role = get_user_role(request.user)
        today = timezone.localdate()
        emp = getattr(request.user, 'employee_profile', None)

        if role in (Role.SUPER_ADMIN, Role.HR_ADMIN):
            active_emps = Employee.objects.filter(employment_status='ACTIVE')
            total_employees = active_emps.count()
            present_today = Attendance.objects.filter(
                date=today, status__in=['PRESENT', 'LATE', 'HALF_DAY']
            ).count()
            on_leave_today = LeaveRequest.objects.filter(
                status='APPROVED', start_date__lte=today, end_date__gte=today
            ).count()
            absent_today = max(0, total_employees - present_today - on_leave_today)
            thirty_days_ago = today - timedelta(days=30)
            new_joiners = active_emps.filter(joining_date__gte=thirty_days_ago).count()

            dept_dist = list(
                Department.objects.filter(is_active=True)
                .annotate(count=Count('employees', filter=models_q_active_emp()))
                .values('id', 'name', 'count')
                .order_by('-count')
            )

            # 7-day attendance overview (single grouped query)
            start_7d = today - timedelta(days=6)
            att_rows = (
                Attendance.objects.filter(date__gte=start_7d, date__lte=today)
                .values('date')
                .annotate(
                    present=Count('id', filter=Q(status__in=['PRESENT', 'HALF_DAY'])),
                    late=Count('id', filter=Q(status='LATE')),
                )
            )
            att_map = {r['date']: r for r in att_rows}
            att_trend = [
                {
                    'date': (today - timedelta(days=i)).strftime('%d %b'),
                    'present': att_map.get(today - timedelta(days=i), {}).get('present', 0),
                    'late': att_map.get(today - timedelta(days=i), {}).get('late', 0),
                }
                for i in range(6, -1, -1)
            ]

            emp_types = list(
                active_emps.values('employment_type').annotate(count=Count('id'))
            )

            pending_leaves = list(
                LeaveRequest.objects.filter(status__in=['PENDING_MANAGER', 'PENDING_HR'])
                .select_related('employee', 'leave_type')
                .order_by('-created_at')[:6]
                .values(
                    'id', 'employee__full_name', 'employee__employee_id',
                    'leave_type__name', 'start_date', 'end_date', 'total_days', 'status',
                )
            )
            recent_activities = list(
                AuditLog.objects.select_related('user')[:8].values(
                    'id', 'action', 'module', 'description', 'user__full_name', 'created_at'
                )
            )
            upcoming_holidays = list(
                Holiday.objects.filter(date__gte=today).order_by('date')[:5].values(
                    'id', 'name', 'date', 'holiday_type'
                )
            )
            return Response({
                'role': role,
                'kpis': {
                    'total_employees': total_employees,
                    'present_today': present_today,
                    'absent_today': absent_today,
                    'on_leave_today': on_leave_today,
                    'new_joiners': new_joiners,
                    'open_positions': JobOpening.objects.filter(status='OPEN').count(),
                },
                'department_distribution': dept_dist,
                'attendance_overview': att_trend,
                'workforce_analytics': emp_types,
                'pending_leave_approvals': pending_leaves,
                'recent_activities': recent_activities,
                'upcoming_holidays': upcoming_holidays,
            })

        if role == Role.MANAGER and emp:
            team = Employee.objects.filter(reporting_manager=emp, employment_status='ACTIVE')
            team_count = team.count()
            present_today = Attendance.objects.filter(
                employee__in=team, date=today, status__in=['PRESENT', 'LATE', 'HALF_DAY']
            ).count()
            on_leave_today = LeaveRequest.objects.filter(
                employee__in=team, status='APPROVED', start_date__lte=today, end_date__gte=today
            ).count()
            absent_today = max(0, team_count - present_today - on_leave_today)
            pending_leaves = list(
                LeaveRequest.objects.filter(employee__in=team, status='PENDING_MANAGER')
                .select_related('employee', 'leave_type')
                .values(
                    'id', 'employee__full_name', 'employee__employee_id',
                    'leave_type__name', 'start_date', 'end_date', 'total_days', 'status',
                )[:8]
            )
            team_leaves = list(
                LeaveRequest.objects.filter(employee__in=team, status='APPROVED', end_date__gte=today)
                .select_related('employee', 'leave_type')
                .values('employee__full_name', 'leave_type__name', 'start_date', 'end_date')[:8]
            )
            avg_rating = PerformanceReview.objects.filter(employee__in=team).aggregate(avg=Avg('rating'))['avg'] or 0
            return Response({
                'role': role,
                'kpis': {
                    'team_size': team_count,
                    'present_today': present_today,
                    'absent_today': absent_today,
                    'on_leave_today': on_leave_today,
                    'pending_approvals': len(pending_leaves),
                    'avg_team_rating': round(float(avg_rating), 2),
                },
                'team_members': list(team.values('id', 'employee_id', 'full_name', 'designation__title', 'email')),
                'pending_leave_approvals': pending_leaves,
                'team_leave_calendar': team_leaves,
            })

        # Employee Dashboard
        today_att = Attendance.objects.filter(employee=emp, date=today).first() if emp else None
        month_att = Attendance.objects.filter(
            employee=emp, date__month=today.month, date__year=today.year
        ) if emp else Attendance.objects.none()
        balances = list(
            LeaveBalance.objects.filter(employee=emp, year=today.year)
            .select_related('leave_type')
            .values('leave_type__name', 'leave_type__code', 'allocated_days', 'used_days')
        ) if emp else []
        for b in balances:
            b['remaining_days'] = float(b['allocated_days']) - float(b['used_days'])
        recent_leaves = list(
            LeaveRequest.objects.filter(employee=emp)
            .select_related('leave_type')
            .order_by('-created_at')[:5]
            .values('id', 'leave_type__name', 'start_date', 'end_date', 'total_days', 'status')
        ) if emp else []
        upcoming_holidays = list(
            Holiday.objects.filter(date__gte=today).order_by('date')[:5].values('id', 'name', 'date', 'holiday_type')
        )
        recent_notifications = list(
            Notification.objects.filter(user=request.user).order_by('-created_at')[:5].values(
                'id', 'title', 'message', 'category', 'is_read', 'created_at'
            )
        )
        latest_payslip = PayrollRecord.objects.filter(employee=emp).order_by('-year', '-month').values(
            'id', 'month', 'year', 'net_salary', 'status'
        ).first() if emp else None
        announcements = list(
            Announcement.objects.filter(is_active=True)[:4].values('id', 'title', 'priority', 'created_at')
        )

        return Response({
            'role': role,
            'today_attendance': {
                'checked_in': bool(today_att and today_att.check_in),
                'checked_out': bool(today_att and today_att.check_out),
                'check_in': today_att.check_in if today_att else None,
                'check_out': today_att.check_out if today_att else None,
                'working_hours': float(today_att.working_hours) if today_att else 0,
                'status': today_att.status if today_att else 'NOT_CHECKED_IN',
                'on_break': bool(today_att and today_att.break_start and not today_att.check_out),
            },
            'monthly_attendance': {
                'present': month_att.filter(status='PRESENT').count(),
                'late': month_att.filter(status='LATE').count(),
                'half_day': month_att.filter(status='HALF_DAY').count(),
                'total_hours': float(month_att.aggregate(s=Sum('working_hours'))['s'] or 0),
            },
            'leave_balances': balances,
            'recent_leave_requests': recent_leaves,
            'upcoming_holidays': upcoming_holidays,
            'recent_notifications': recent_notifications,
            'latest_payslip': latest_payslip,
            'announcements': announcements,
        })


def models_q_active_emp():
    from django.db.models import Q
    return Q(employees__is_deleted=False, employees__employment_status='ACTIVE')


def _build_report_dataset(report_type, params, user):
    role = get_user_role(user)
    emp_profile = getattr(user, 'employee_profile', None)
    start_date = params.get('start_date')
    end_date = params.get('end_date')
    dept_id = params.get('department')

    if report_type == 'employees':
        qs = Employee.objects.select_related('department', 'designation').all()
        if role == Role.MANAGER and emp_profile:
            qs = qs.filter(reporting_manager=emp_profile)
        if dept_id:
            qs = qs.filter(department_id=dept_id)
        headers = ['Employee ID', 'Full Name', 'Email', 'Department', 'Designation', 'Type', 'Status', 'Joining Date']
        rows = [
            [e.employee_id, e.full_name, e.email, e.department.name if e.department else '-',
             e.designation.title if e.designation else '-', e.employment_type, e.employment_status, str(e.joining_date)]
            for e in qs
        ]
        return 'Employee Directory Report', headers, rows

    if report_type == 'attendance':
        qs = Attendance.objects.select_related('employee__department').all()
        if role == Role.MANAGER and emp_profile:
            qs = qs.filter(employee__reporting_manager=emp_profile)
        if start_date:
            qs = qs.filter(date__gte=start_date)
        if end_date:
            qs = qs.filter(date__lte=end_date)
        if dept_id:
            qs = qs.filter(employee__department_id=dept_id)
        headers = ['Date', 'Emp ID', 'Employee', 'Department', 'Status', 'Hours', 'Overtime', 'Late']
        rows = [
            [str(a.date), a.employee.employee_id, a.employee.full_name,
             a.employee.department.name if a.employee.department else '-',
             a.status, str(a.working_hours), str(a.overtime_hours), 'Yes' if a.is_late else 'No']
            for a in qs[:500]
        ]
        return 'Attendance Report', headers, rows

    if report_type == 'leaves':
        qs = LeaveRequest.objects.select_related('employee__department', 'leave_type').all()
        if role == Role.MANAGER and emp_profile:
            qs = qs.filter(employee__reporting_manager=emp_profile)
        if start_date:
            qs = qs.filter(start_date__gte=start_date)
        if end_date:
            qs = qs.filter(end_date__lte=end_date)
        if dept_id:
            qs = qs.filter(employee__department_id=dept_id)
        headers = ['Emp ID', 'Employee', 'Leave Type', 'From', 'To', 'Days', 'Status']
        rows = [
            [l.employee.employee_id, l.employee.full_name, l.leave_type.name,
             str(l.start_date), str(l.end_date), str(l.total_days), l.status]
            for l in qs[:500]
        ]
        return 'Leave Report', headers, rows

    if report_type == 'payroll':
        if role not in (Role.SUPER_ADMIN, Role.HR_ADMIN):
            return 'Payroll Report', ['Notice'], [['Restricted to HR/Super Admin']]
        qs = PayrollRecord.objects.select_related('employee__department').all()
        if dept_id:
            qs = qs.filter(employee__department_id=dept_id)
        headers = ['Period', 'Emp ID', 'Employee', 'Basic', 'Gross', 'Deductions', 'Net Salary', 'Status']
        rows = [
            [f'{p.month:02d}/{p.year}', p.employee.employee_id, p.employee.full_name,
             str(p.basic_salary), str(p.gross_salary), str(p.total_deductions), str(p.net_salary), p.status]
            for p in qs[:500]
        ]
        return 'Payroll Report', headers, rows

    if report_type == 'departments':
        qs = Department.objects.all()
        headers = ['Code', 'Department', 'Head', 'Active Employees', 'Status']
        rows = [
            [d.code, d.name, d.head.full_name if d.head else '-',
             str(d.employees.filter(is_deleted=False, employment_status='ACTIVE').count()),
             'Active' if d.is_active else 'Inactive']
            for d in qs
        ]
        return 'Department Report', headers, rows

    if report_type == 'recruitment':
        qs = Candidate.objects.select_related('job_opening').all()
        headers = ['Candidate', 'Email', 'Job Opening', 'Source', 'Stage']
        rows = [[c.full_name, c.email, c.job_opening.title, c.source, c.stage] for c in qs[:500]]
        return 'Recruitment Pipeline Report', headers, rows

    if report_type == 'performance':
        qs = PerformanceReview.objects.select_related('employee', 'reviewer').all()
        if role == Role.MANAGER and emp_profile:
            qs = qs.filter(employee__reporting_manager=emp_profile)
        headers = ['Period', 'Emp ID', 'Employee', 'Reviewer', 'Rating', 'Status']
        rows = [
            [r.review_period, r.employee.employee_id, r.employee.full_name,
             r.reviewer.full_name if r.reviewer else '-', str(r.rating), r.status]
            for r in qs[:500]
        ]
        return 'Performance Review Report', headers, rows

    # joining_exit
    qs = Employee.objects.select_related('department').all()
    headers = ['Emp ID', 'Employee', 'Department', 'Joining Date', 'Offboarding Date', 'Status']
    rows = [
        [e.employee_id, e.full_name, e.department.name if e.department else '-',
         str(e.joining_date), str(e.offboarding_date or '-'), e.employment_status]
        for e in qs
    ]
    return 'Joining & Exit Report', headers, rows


class ReportDataView(APIView):
    permission_classes = [IsManagerOrAbove]

    def get(self, request):
        report_type = request.query_params.get('type', 'employees')
        title, headers, rows = _build_report_dataset(report_type, request.query_params, request.user)
        return Response({'title': title, 'headers': headers, 'rows': rows, 'count': len(rows)})


class ReportExportView(APIView):
    permission_classes = [IsManagerOrAbove]

    def get(self, request):
        report_type = request.query_params.get('type', 'employees')
        fmt = request.query_params.get('export_format', 'pdf').lower()
        title, headers, rows = _build_report_dataset(report_type, request.query_params, request.user)

        if fmt == 'excel':
            wb = Workbook()
            ws = wb.active
            ws.title = report_type[:30]
            ws.append(headers)
            header_fill = PatternFill(start_color='193B35', end_color='193B35', fill_type='solid')
            header_font = Font(color='FFFFFF', bold=True)
            for cell in ws[1]:
                cell.fill = header_fill
                cell.font = header_font
            for r in rows:
                ws.append(r)
            out = BytesIO()
            wb.save(out)
            out.seek(0)
            resp = HttpResponse(out.getvalue(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
            resp['Content-Disposition'] = f'attachment; filename="peoply_{report_type}_report.xlsx"'
            return resp

        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=landscape(A4), rightMargin=12 * mm, leftMargin=12 * mm, topMargin=15 * mm, bottomMargin=15 * mm)
        styles = getSampleStyleSheet()
        elements = [
            Paragraph(f'<b>PEOPLY — {title}</b>', styles['Heading2']),
            Spacer(1, 4 * mm),
        ]
        table_data = [headers] + (rows if rows else [['No records found'] + [''] * (len(headers) - 1)])
        tbl = Table(table_data, repeatRows=1)
        tbl.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#193B35')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#CCCCCC')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F7F6F2')]),
            ('PADDING', (0, 0), (-1, -1), 5),
        ]))
        elements.append(tbl)
        doc.build(elements)
        buffer.seek(0)
        resp = HttpResponse(buffer.getvalue(), content_type='application/pdf')
        resp['Content-Disposition'] = f'attachment; filename="peoply_{report_type}_report.pdf"'
        return resp
