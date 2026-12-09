from django.core import mail
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import CompanySettings, Role, User


@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class EmployeeEmailNotificationTests(APITestCase):
    def setUp(self):
        CompanySettings.objects.create(company_name='PEOPLY Test', email='hr@peoply.local')
        hr_role = Role.objects.create(name=Role.HR_ADMIN, display_name='HR Admin')
        self.hr_user = User.objects.create_user(
            email='hr.admin@peoply.local',
            password='Password@123',
            full_name='Priya Nair',
            role=hr_role,
        )
        self.client.force_authenticate(user=self.hr_user)

    def test_add_and_offboard_employee_send_emails(self):
        create_res = self.client.post(
            '/api/v1/employees/',
            {
                'employee_id': 'PEP-9001',
                'full_name': 'Karthik Raj',
                'email': 'karthik@peoply.local',
                'joining_date': '2026-12-09',
            },
            format='json',
        )
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(len(mail.outbox), 2)
        self.assertIn('karthik@peoply.local', mail.outbox[0].to)
        self.assertIn('hr@peoply.local', mail.outbox[1].to)

        mail.outbox.clear()
        emp_id = create_res.data['id']
        offboard_res = self.client.post(
            f'/api/v1/employees/{emp_id}/offboard/',
            {'offboarding_reason': 'Resignation accepted'},
            format='json',
        )
        self.assertEqual(offboard_res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(mail.outbox), 2)
        self.assertIn('Resignation / Offboarding', mail.outbox[0].subject)
        self.assertIn('karthik@peoply.local', mail.outbox[0].to)
        self.assertIn('hr@peoply.local', mail.outbox[1].to)
