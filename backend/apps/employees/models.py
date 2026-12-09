from django.conf import settings
from django.db import models
from apps.accounts.base import SoftDeleteModel


class Employee(SoftDeleteModel):
    """Core employee profile linked to User, Department, Designation, and Shift."""

    EMPLOYMENT_TYPE_CHOICES = [
        ('FULL_TIME', 'Full Time'),
        ('PART_TIME', 'Part Time'),
        ('CONTRACT', 'Contract'),
        ('INTERN', 'Intern'),
    ]

    EMPLOYMENT_STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('ONBOARDING', 'Onboarding'),
        ('ON_LEAVE', 'On Leave'),
        ('OFFBOARDED', 'Offboarded'),
        ('TERMINATED', 'Terminated'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='employee_profile',
    )
    employee_id = models.CharField(max_length=20, unique=True, db_index=True, blank=True)
    full_name = models.CharField(max_length=150, db_index=True)
    email = models.EmailField(unique=True, db_index=True)
    phone = models.CharField(max_length=25, blank=True)
    address = models.TextField(blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(
        max_length=20,
        choices=[('MALE', 'Male'), ('FEMALE', 'Female'), ('OTHER', 'Other')],
        blank=True,
    )
    profile_photo = models.ImageField(upload_to='employees/photos/', null=True, blank=True)

    department = models.ForeignKey(
        'departments.Department',
        on_delete=models.PROTECT,
        related_name='employees',
        null=True,
        blank=True,
    )
    designation = models.ForeignKey(
        'departments.Designation',
        on_delete=models.SET_NULL,
        related_name='employees',
        null=True,
        blank=True,
    )
    reporting_manager = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='direct_reports',
    )
    shift = models.ForeignKey(
        'departments.Shift',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='employees',
    )

    joining_date = models.DateField(db_index=True)
    offboarding_date = models.DateField(null=True, blank=True)
    offboarding_reason = models.TextField(blank=True)
    employment_type = models.CharField(
        max_length=20, choices=EMPLOYMENT_TYPE_CHOICES, default='FULL_TIME'
    )
    employment_status = models.CharField(
        max_length=20, choices=EMPLOYMENT_STATUS_CHOICES, default='ACTIVE', db_index=True
    )

    # Emergency Contact
    emergency_contact_name = models.CharField(max_length=120, blank=True)
    emergency_contact_relation = models.CharField(max_length=60, blank=True)
    emergency_contact_phone = models.CharField(max_length=25, blank=True)

    # Confidential Bank Details
    bank_name = models.CharField(max_length=120, blank=True)
    bank_account_number = models.CharField(max_length=40, blank=True)
    bank_ifsc_code = models.CharField(max_length=20, blank=True)
    pan_number = models.CharField(max_length=20, blank=True)
    uan_number = models.CharField(max_length=25, blank=True)

    class Meta:
        db_table = 'employees'
        ordering = ['employee_id']
        indexes = [
            models.Index(fields=['department', 'employment_status']),
            models.Index(fields=['reporting_manager', 'employment_status']),
        ]

    def save(self, *args, **kwargs):
        if not self.employee_id:
            last = Employee.all_objects.order_by('-id').first()
            next_num = (last.id + 1) if last else 1
            self.employee_id = f'PEP-{next_num:04d}'
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.employee_id} - {self.full_name}'


class ReportingRelationship(SoftDeleteModel):
    """Explicit reporting lines (Primary / Functional) with effective dates."""

    employee = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name='reporting_lines'
    )
    manager = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name='managed_lines'
    )
    relationship_type = models.CharField(
        max_length=20,
        choices=[('PRIMARY', 'Primary'), ('FUNCTIONAL', 'Functional')],
        default='PRIMARY',
    )
    effective_from = models.DateField()
    effective_to = models.DateField(null=True, blank=True)

    class Meta:
        db_table = 'reporting_relationships'
        ordering = ['-effective_from']

    def __str__(self):
        return f'{self.employee.employee_id} -> {self.manager.employee_id} ({self.relationship_type})'

