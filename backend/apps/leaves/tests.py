from django.core import mail
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import CompanySettings, Role, User
from apps.employees.models import Employee
from apps.leaves.models import LeaveType


@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class LeaveEmailNotificationTests(APITestCase):
    def setUp(self):
        CompanySettings.objects.create(company_name='PEOPLY Test', email='hr@peoply.local', leave_approval_levels=1)
        hr_role = Role.objects.create(name=Role.HR_ADMIN, display_name='HR Admin')
        emp_role = Role.objects.create(name=Role.EMPLOYEE, display_name='Employee')

        self.hr_user = User.objects.create_user(email='hr.mgr@peoply.local', password='Password@123', full_name='Priya Nair', role=hr_role)
        self.emp_user = User.objects.create_user(email='ananya@peoply.local', password='Password@123', full_name='Ananya Sharma', role=emp_role)

        self.hr_emp = Employee.objects.create(user=self.hr_user, employee_id='PEP-0002', full_name='Priya Nair', email='hr.mgr@peoply.local', joining_date='2025-01-01')
        self.emp = Employee.objects.create(user=self.emp_user, employee_id='PEP-0004', full_name='Ananya Sharma', email='ananya@peoply.local', reporting_manager=self.hr_emp, joining_date='2026-01-01')
        self.leave_type = LeaveType.objects.create(code='CL', name='Casual Leave', days_per_year=10, is_paid=True)

    def test_leave_apply_and_approve_send_emails(self):
        self.client.force_authenticate(user=self.emp_user)
        res = self.client.post(
            '/api/v1/leaves/requests/',
            {
                'leave_type': self.leave_type.id,
                'start_date': '2026-12-15',
                'end_date': '2026-12-16',
                'reason': 'Personal work',
            },
            format='json',
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(len(mail.outbox), 2)
        self.assertIn('ananya@peoply.local', mail.outbox[0].to)
        self.assertIn('hr.mgr@peoply.local', mail.outbox[1].to)

        mail.outbox.clear()
        self.client.force_authenticate(user=self.hr_user)
        leave_id = res.data['id']
        app_res = self.client.post(f'/api/v1/leaves/requests/{leave_id}/approve/', {'remarks': 'Approved'}, format='json')
        self.assertEqual(app_res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('Approved', mail.outbox[0].subject)
        self.assertIn('ananya@peoply.local', mail.outbox[0].to)
