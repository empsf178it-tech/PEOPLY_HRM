from datetime import date, timedelta
from decimal import Decimal
from django.core.management import call_command
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.attendance.models import Attendance
from apps.employees.models import Employee
from apps.leaves.models import LeaveBalance, LeaveRequest, LeaveType
from apps.payroll.models import PayrollRecord
from apps.recruitment.models import Candidate, JobOpening


class PeoplyEndToEndAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_data')

    def _login(self, email, password='Peoply@123'):
        res = self.client.post('/api/v1/auth/login/', {'email': email, 'password': password}, format='json')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {res.data["access"]}')
        return res.data['user']

    def test_auth_login_and_me(self):
        user_data = self._login('employee@peoply.local')
        self.assertEqual(user_data['role_name'], 'EMPLOYEE')
        me = self.client.get('/api/v1/auth/me/')
        self.assertEqual(me.status_code, status.HTTP_200_OK)
        self.assertEqual(me.data['email'], 'employee@peoply.local')

    def test_rbac_boundaries(self):
        self._login('employee@peoply.local')
        # Employee cannot access admin endpoints
        self.assertEqual(self.client.get('/api/v1/auth/users/').status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.patch('/api/v1/auth/settings/', {'company_name': 'Hacked'}).status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.get('/api/v1/payroll/structures/').status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.post('/api/v1/employees/', {'full_name': 'X'}).status_code, status.HTTP_403_FORBIDDEN)

        # HR Admin cannot access Super Admin settings write or user management
        self._login('hr@peoply.local')
        self.assertEqual(self.client.get('/api/v1/auth/users/').status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.patch('/api/v1/auth/settings/', {'company_name': 'X'}).status_code, status.HTTP_403_FORBIDDEN)
        # HR Admin CAN access salary structures & employees
        self.assertEqual(self.client.get('/api/v1/payroll/structures/').status_code, status.HTTP_200_OK)

    def test_attendance_checkin_duplicate_and_checkout(self):
        self._login('employee@peoply.local')
        res1 = self.client.post('/api/v1/attendance/logs/check_in/', {}, format='json')
        self.assertEqual(res1.status_code, status.HTTP_201_CREATED)
        # Duplicate check-in must be rejected
        res_dup = self.client.post('/api/v1/attendance/logs/check_in/', {}, format='json')
        self.assertEqual(res_dup.status_code, status.HTTP_400_BAD_REQUEST)
        # Check-out succeeds
        res_out = self.client.post('/api/v1/attendance/logs/check_out/', {}, format='json')
        self.assertEqual(res_out.status_code, status.HTTP_200_OK)
        self.assertIsNotNone(res_out.data['check_out'])

    def test_leave_two_level_approval_and_balance_deduction(self):
        self._login('employee@peoply.local')
        emp = Employee.objects.get(email='employee@peoply.local')
        lt = LeaveType.objects.get(code='AL')
        start = timezone.localdate() + timedelta(days=20)
        end = start + timedelta(days=1)

        apply_res = self.client.post('/api/v1/leaves/requests/', {
            'leave_type': lt.id,
            'start_date': str(start),
            'end_date': str(end),
            'reason': 'Annual vacation',
        }, format='json')
        self.assertEqual(apply_res.status_code, status.HTTP_201_CREATED)
        req_id = apply_res.data['id']
        self.assertEqual(apply_res.data['status'], 'PENDING_MANAGER')

        # Manager approves -> moves to PENDING_HR
        self._login('manager@peoply.local')
        mgr_res = self.client.post(f'/api/v1/leaves/requests/{req_id}/approve/', {'remarks': 'Approved by manager'}, format='json')
        self.assertEqual(mgr_res.status_code, status.HTTP_200_OK)
        self.assertEqual(mgr_res.data['status'], 'PENDING_HR')

        # HR approves -> moves to APPROVED and deducts 2 days
        self._login('hr@peoply.local')
        hr_res = self.client.post(f'/api/v1/leaves/requests/{req_id}/approve/', {'remarks': 'Approved by HR'}, format='json')
        self.assertEqual(hr_res.status_code, status.HTTP_200_OK)
        self.assertEqual(hr_res.data['status'], 'APPROVED')

        bal = LeaveBalance.objects.get(employee=emp, leave_type=lt, year=start.year)
        self.assertEqual(bal.used_days, Decimal('2.0'))

    def test_payroll_process_and_pdf_payslip(self):
        self._login('hr@peoply.local')
        today = timezone.localdate()
        res = self.client.post('/api/v1/payroll/records/process_payroll/', {
            'month': today.month,
            'year': today.year,
        }, format='json')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertGreater(res.data['processed_count'], 0)

        rec_id = res.data['records'][0]['id']
        pdf_res = self.client.get(f'/api/v1/payroll/records/{rec_id}/download_payslip/')
        self.assertEqual(pdf_res.status_code, status.HTTP_200_OK)
        self.assertEqual(pdf_res['Content-Type'], 'application/pdf')

    def test_recruitment_convert_to_employee(self):
        self._login('hr@peoply.local')
        cand = Candidate.objects.first()
        res = self.client.post(f'/api/v1/recruitment/candidates/{cand.id}/convert_to_employee/', {}, format='json')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertTrue(res.data['employee_code'].startswith('PEP-'))

    def test_reports_and_exports(self):
        self._login('superadmin@peoply.local')
        summary = self.client.get('/api/v1/reports/summary/?type=employees')
        self.assertEqual(summary.status_code, status.HTTP_200_OK)
        self.assertGreater(summary.data['count'], 0)

        pdf = self.client.get('/api/v1/reports/export/?type=employees&export_format=pdf')
        self.assertEqual(pdf.status_code, status.HTTP_200_OK)
        self.assertEqual(pdf['Content-Type'], 'application/pdf')

        xlsx = self.client.get('/api/v1/reports/export/?type=employees&export_format=excel')
        self.assertEqual(xlsx.status_code, status.HTTP_200_OK)

    def test_forgot_and_reset_password_via_otp(self):
        import re
        from django.core import mail
        from django.test import override_settings
        from apps.accounts.models import PasswordResetToken

        with override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend'):
            res = self.client.post('/api/v1/auth/forgot-password/', {'email': 'employee@peoply.local'}, format='json')
            self.assertEqual(res.status_code, status.HTTP_200_OK)
            self.assertNotIn('dev_otp', res.data)
            self.assertEqual(len(mail.outbox), 1)
            match = re.search(r'\b(\d{6})\b', mail.outbox[0].body)
            self.assertIsNotNone(match)
            otp = match.group(1)

        token_obj = PasswordResetToken.objects.filter(user__email='employee@peoply.local', otp_code=otp).first()
        self.assertIsNotNone(token_obj)

        bad_verify = self.client.post(
            '/api/v1/auth/verify-otp/',
            {'email': 'employee@peoply.local', 'otp': '000000'},
            format='json',
        )
        self.assertEqual(bad_verify.status_code, status.HTTP_400_BAD_REQUEST)

        good_verify = self.client.post(
            '/api/v1/auth/verify-otp/',
            {'email': 'employee@peoply.local', 'otp': otp},
            format='json',
        )
        self.assertEqual(good_verify.status_code, status.HTTP_200_OK)

        reset_res = self.client.post(
            '/api/v1/auth/reset-password/',
            {'email': 'employee@peoply.local', 'otp': otp, 'new_password': 'weak'},
            format='json',
        )
        self.assertEqual(reset_res.status_code, status.HTTP_400_BAD_REQUEST)

        reuse_res = self.client.post(
            '/api/v1/auth/reset-password/',
            {'email': 'employee@peoply.local', 'otp': otp, 'new_password': 'Peoply@123'},
            format='json',
        )
        self.assertEqual(reuse_res.status_code, status.HTTP_400_BAD_REQUEST)

        ok_res = self.client.post(
            '/api/v1/auth/reset-password/',
            {'email': 'employee@peoply.local', 'otp': otp, 'new_password': 'StrongPass#2026'},
            format='json',
        )
        self.assertEqual(ok_res.status_code, status.HTTP_200_OK)

        login_res = self.client.post('/api/v1/auth/login/', {'email': 'employee@peoply.local', 'password': 'StrongPass#2026'}, format='json')
        self.assertEqual(login_res.status_code, status.HTTP_200_OK)
