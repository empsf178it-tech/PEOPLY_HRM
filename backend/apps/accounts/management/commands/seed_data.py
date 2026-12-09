from datetime import date, datetime, time, timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import CompanySettings, Permission, Role, RolePermission, User
from apps.attendance.models import Attendance
from apps.departments.models import Department, Designation, Holiday, Shift
from apps.employees.models import Employee, ReportingRelationship
from apps.leaves.models import LeaveBalance, LeaveRequest, LeaveType
from apps.notifications.models import Announcement, Notification
from apps.payroll.models import PayrollRecord, Payslip, SalaryStructure
from apps.performance.models import EmployeeGoal, PerformanceReview
from apps.recruitment.models import Candidate, Interview, JobOpening


class Command(BaseCommand):
    help = 'Seed PEOPLY with initial roles, permissions, company settings, and realistic sample data.'

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write('Seeding PEOPLY database...')

        # 1. Roles
        roles = {}
        role_defs = [
            (Role.SUPER_ADMIN, 'Super Admin', 'Full system access across all modules and settings.'),
            (Role.HR_ADMIN, 'HR Admin', 'Manage employees, attendance, leave, payroll, recruitment, and reports.'),
            (Role.MANAGER, 'Manager', 'Manage assigned team attendance, leave approvals, and performance.'),
            (Role.EMPLOYEE, 'Employee', 'Personal self-service dashboard, attendance, leave, and payslips.'),
        ]
        for code, display, desc in role_defs:
            roles[code], _ = Role.objects.get_or_create(
                name=code, defaults={'display_name': display, 'description': desc}
            )

        # 2. Permissions
        perm_defs = [
            ('manage_settings', 'Manage Company Settings', 'settings'),
            ('manage_users', 'Manage User Accounts & Roles', 'accounts'),
            ('manage_employees', 'Add/Edit/Offboard Employees', 'employees'),
            ('manage_attendance', 'Manage All Attendance', 'attendance'),
            ('approve_leave_hr', 'Final HR Leave Approval', 'leaves'),
            ('approve_leave_manager', 'Team Manager Leave Approval', 'leaves'),
            ('process_payroll', 'Process Payroll & Payslips', 'payroll'),
            ('manage_recruitment', 'Manage Jobs & Candidates', 'recruitment'),
            ('review_performance', 'Conduct Performance Reviews', 'performance'),
            ('manage_documents', 'Upload & Manage Documents', 'documents'),
            ('view_reports', 'View & Export Reports', 'reports'),
        ]
        perms = {}
        for code, name, mod in perm_defs:
            perms[code], _ = Permission.objects.get_or_create(
                code=code, defaults={'name': name, 'module': mod}
            )
        for p in perms.values():
            RolePermission.objects.get_or_create(role=roles[Role.SUPER_ADMIN], permission=p)
        for code in ('manage_employees', 'manage_attendance', 'approve_leave_hr', 'process_payroll', 'manage_recruitment', 'review_performance', 'manage_documents', 'view_reports'):
            RolePermission.objects.get_or_create(role=roles[Role.HR_ADMIN], permission=perms[code])
        for code in ('approve_leave_manager', 'review_performance', 'view_reports'):
            RolePermission.objects.get_or_create(role=roles[Role.MANAGER], permission=perms[code])

        # 3. Company Settings
        CompanySettings.objects.get_or_create(
            pk=1,
            defaults={
                'company_name': 'PEOPLY Technologies Pvt. Ltd.',
                'tagline': 'People. Work. Growth.',
                'email': 'people@peoply.local',
                'phone': '+91 80 4120 8800',
                'address': '14th Floor, Prestige Meridian, MG Road, Bengaluru 560001',
                'working_days': ['MON', 'TUE', 'WED', 'THU', 'FRI'],
            },
        )

        # 4. Departments & Designations
        dept_eng, _ = Department.objects.get_or_create(code='ENG', defaults={'name': 'Engineering', 'description': 'Product engineering & platform architecture'})
        dept_hr, _ = Department.objects.get_or_create(code='PNC', defaults={'name': 'People & Culture', 'description': 'HR operations, talent & employee experience'})
        dept_fin, _ = Department.objects.get_or_create(code='FIN', defaults={'name': 'Finance & Payroll', 'description': 'Accounting, compliance & payroll'})
        dept_des, _ = Department.objects.get_or_create(code='DES', defaults={'name': 'Product Design', 'description': 'UX research & enterprise UI design'})

        des_cto, _ = Designation.objects.get_or_create(title='VP of Engineering', department=dept_eng, defaults={'level': 'L7'})
        des_em, _ = Designation.objects.get_or_create(title='Engineering Manager', department=dept_eng, defaults={'level': 'L6'})
        des_swe, _ = Designation.objects.get_or_create(title='Senior Software Engineer', department=dept_eng, defaults={'level': 'L4'})
        des_hr_lead, _ = Designation.objects.get_or_create(title='HR Business Partner', department=dept_hr, defaults={'level': 'L5'})
        des_fin, _ = Designation.objects.get_or_create(title='Finance Controller', department=dept_fin, defaults={'level': 'L5'})
        des_ux, _ = Designation.objects.get_or_create(title='Lead Product Designer', department=dept_des, defaults={'level': 'L5'})

        # 5. Shifts & Holidays
        shift_gen, _ = Shift.objects.get_or_create(
            name='General Day Shift',
            defaults={'start_time': time(9, 30), 'end_time': time(18, 30), 'grace_minutes': 15, 'break_minutes': 60, 'weekly_off_days': ['SAT', 'SUN'], 'is_default': True},
        )
        Shift.objects.get_or_create(
            name='Flexible Product Shift',
            defaults={'start_time': time(10, 30), 'end_time': time(19, 30), 'grace_minutes': 20, 'break_minutes': 60, 'weekly_off_days': ['SAT', 'SUN'], 'department': dept_eng},
        )

        today = timezone.localdate()
        holidays_data = [
            ('New Year Day', date(today.year, 1, 1), 'PUBLIC'),
            ('Republic Day', date(today.year, 1, 26), 'PUBLIC'),
            ('Independence Day', date(today.year, 8, 15), 'PUBLIC'),
            ('Gandhi Jayanti', date(today.year, 10, 2), 'PUBLIC'),
            ('Christmas Day', date(today.year, 12, 25), 'PUBLIC'),
            ('PEOPLY Foundation Day', today + timedelta(days=14), 'COMPANY'),
        ]
        for h_name, h_date, h_type in holidays_data:
            Holiday.objects.get_or_create(date=h_date, defaults={'name': h_name, 'holiday_type': h_type})

        # 6. Users & Employees
        def make_emp(email, name, role_code, dept, desig, manager=None, joined_days_ago=365, basic=60000):
            user, created = User.objects.get_or_create(
                email=email,
                defaults={'full_name': name, 'role': roles[role_code], 'is_active': True, 'is_staff': role_code == Role.SUPER_ADMIN},
            )
            if created:
                user.set_password('Peoply@123')
                user.save()
            emp, _ = Employee.objects.get_or_create(
                email=email,
                defaults={
                    'user': user,
                    'full_name': name,
                    'phone': '+91 98450 12345',
                    'address': 'Bengaluru, India',
                    'department': dept,
                    'designation': desig,
                    'reporting_manager': manager,
                    'shift': shift_gen,
                    'joining_date': today - timedelta(days=joined_days_ago),
                    'employment_type': 'FULL_TIME',
                    'employment_status': 'ACTIVE',
                    'emergency_contact_name': 'Primary Family Contact',
                    'emergency_contact_relation': 'Spouse',
                    'emergency_contact_phone': '+91 98450 99999',
                    'bank_name': 'HDFC Bank',
                    'bank_account_number': '50100234891201',
                    'bank_ifsc_code': 'HDFC0000142',
                    'pan_number': 'ABCDE1234F',
                },
            )
            if manager:
                ReportingRelationship.objects.get_or_create(
                    employee=emp, manager=manager, relationship_type='PRIMARY',
                    defaults={'effective_from': emp.joining_date},
                )
            SalaryStructure.objects.get_or_create(
                employee=emp,
                defaults={
                    'basic_salary': Decimal(str(basic)),
                    'hra': Decimal(str(round(basic * 0.4, 2))),
                    'conveyance_allowance': Decimal('3000.00'),
                    'medical_allowance': Decimal('2500.00'),
                    'special_allowance': Decimal(str(round(basic * 0.25, 2))),
                    'pf_applicable': True,
                    'esi_applicable': basic <= 15000,
                    'pt_applicable': True,
                    'effective_from': emp.joining_date,
                },
            )
            return emp

        emp_super = make_emp('superadmin@peoply.local', 'Arjun Mehta', Role.SUPER_ADMIN, dept_eng, des_cto, None, 720, 140000)
        emp_hr = make_emp('hr@peoply.local', 'Priya Nair', Role.HR_ADMIN, dept_hr, des_hr_lead, emp_super, 540, 85000)
        emp_mgr = make_emp('manager@peoply.local', 'Rohan Kulkarni', Role.MANAGER, dept_eng, des_em, emp_super, 450, 110000)
        emp_dev1 = make_emp('employee@peoply.local', 'Ananya Sharma', Role.EMPLOYEE, dept_eng, des_swe, emp_mgr, 200, 65000)
        emp_dev2 = make_emp('vikram.rao@peoply.local', 'Vikram Rao', Role.EMPLOYEE, dept_eng, des_swe, emp_mgr, 18, 60000)
        emp_ux = make_emp('kavya.iyer@peoply.local', 'Kavya Iyer', Role.EMPLOYEE, dept_des, des_ux, emp_super, 120, 75000)
        emp_fin = make_emp('siddharth.sen@peoply.local', 'Siddharth Sen', Role.EMPLOYEE, dept_fin, des_fin, emp_super, 300, 80000)

        dept_eng.head = emp_super
        dept_eng.save(update_fields=['head'])
        dept_hr.head = emp_hr
        dept_hr.save(update_fields=['head'])

        # 7. Leave Types & Balances
        lt_annual, _ = LeaveType.objects.get_or_create(code='AL', defaults={'name': 'Annual Leave', 'days_per_year': 18, 'is_paid': True, 'carry_forward': True})
        lt_casual, _ = LeaveType.objects.get_or_create(code='CL', defaults={'name': 'Casual Leave', 'days_per_year': 10, 'is_paid': True})
        lt_sick, _ = LeaveType.objects.get_or_create(code='SL', defaults={'name': 'Sick Leave', 'days_per_year': 8, 'is_paid': True})
        LeaveType.objects.get_or_create(code='UL', defaults={'name': 'Unpaid Leave', 'days_per_year': 30, 'is_paid': False})

        all_emps = [emp_super, emp_hr, emp_mgr, emp_dev1, emp_dev2, emp_ux, emp_fin]
        for e in all_emps:
            for lt in (lt_annual, lt_casual, lt_sick):
                LeaveBalance.objects.get_or_create(
                    employee=e, leave_type=lt, year=today.year,
                    defaults={'allocated_days': lt.days_per_year, 'used_days': Decimal('0.0')},
                )

        # Sample pending leave request
        LeaveRequest.objects.get_or_create(
            employee=emp_dev1,
            leave_type=lt_casual,
            start_date=today + timedelta(days=5),
            end_date=today + timedelta(days=6),
            defaults={'total_days': Decimal('2.0'), 'reason': 'Family function out of town', 'status': 'PENDING_MANAGER'},
        )

        # 8. Attendance (past 5 days)
        for offset in range(1, 6):
            d = today - timedelta(days=offset)
            if d.weekday() < 5:
                for e in all_emps:
                    ci = timezone.make_aware(datetime.combine(d, time(9, 25)))
                    co = timezone.make_aware(datetime.combine(d, time(18, 35)))
                    Attendance.objects.get_or_create(
                        employee=e, date=d,
                        defaults={'check_in': ci, 'check_out': co, 'working_hours': Decimal('8.17'), 'status': 'PRESENT'},
                    )

        # 9. Sample Payroll for last month
        last_month_date = today.replace(day=1) - timedelta(days=1)
        for e in all_emps:
            s = e.salary_structure
            gross = s.gross_monthly
            pf = (s.basic_salary * Decimal('0.12')).quantize(Decimal('0.01'))
            pt = Decimal('200.00')
            net = gross - pf - pt
            rec, _ = PayrollRecord.objects.get_or_create(
                employee=e, month=last_month_date.month, year=last_month_date.year,
                defaults={
                    'working_days': 22, 'present_days': Decimal('22.0'),
                    'basic_salary': s.basic_salary, 'total_allowances': s.total_allowances,
                    'gross_salary': gross, 'pf_deduction': pf, 'professional_tax': pt,
                    'total_deductions': pf + pt, 'net_salary': net,
                    'status': 'PAID', 'paid_on': last_month_date,
                },
            )
            Payslip.objects.get_or_create(
                payroll_record=rec,
                defaults={'payslip_number': f'PSL-{last_month_date.year}{last_month_date.month:02d}-{e.employee_id}'},
            )

        # 10. Recruitment
        job1, _ = JobOpening.objects.get_or_create(
            title='Backend Python / Django Engineer',
            department=dept_eng,
            defaults={'designation': des_swe, 'positions_count': 2, 'experience_required': '3-5 Years', 'salary_range': '16 - 24 LPA', 'description': 'Build scalable REST APIs and MySQL data pipelines for PEOPLY.', 'status': 'OPEN'},
        )
        cand1, _ = Candidate.objects.get_or_create(
            email='neha.kapoor@example.com', job_opening=job1,
            defaults={'full_name': 'Neha Kapoor', 'phone': '+91 98111 22334', 'stage': 'INTERVIEW', 'source': 'LinkedIn'},
        )
        Interview.objects.get_or_create(
            candidate=cand1, interviewer=emp_mgr,
            defaults={'scheduled_at': timezone.now() + timedelta(days=2), 'mode': 'VIDEO', 'meeting_link': 'https://meet.peoply.local/eng-01'},
        )

        # 11. Performance
        EmployeeGoal.objects.get_or_create(
            employee=emp_dev1, title='Deliver Payroll PDF Engine',
            defaults={'kpi_metric': '100% automated payslip generation', 'target_date': today + timedelta(days=30), 'progress_percent': 75, 'status': 'IN_PROGRESS'},
        )
        PerformanceReview.objects.get_or_create(
            employee=emp_dev1, review_period=f'H1 {today.year}',
            defaults={'reviewer': emp_mgr, 'rating': Decimal('4.5'), 'strengths': 'Strong Django architecture & clean code', 'manager_feedback': 'Consistently exceeds delivery milestones.', 'status': 'COMPLETED'},
        )

        # 12. Announcements & Notifications
        Announcement.objects.get_or_create(
            title='Welcome to PEOPLY Enterprise HRMS',
            defaults={'content': 'All attendance, leave requests, and monthly payslips are now centralized on PEOPLY.', 'priority': 'HIGH', 'created_by': emp_hr.user},
        )
        for e in all_emps:
            if e.user and not Notification.objects.filter(user=e.user).exists():
                Notification.objects.create(
                    user=e.user, title='Welcome to PEOPLY',
                    message='Your employee self-service workspace is ready.', category='SYSTEM',
                )

        self.stdout.write(self.style.SUCCESS('PEOPLY seed data created successfully!'))

