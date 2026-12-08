from django.db import models
from apps.accounts.base import SoftDeleteModel, TimeStampedModel


class LeaveType(SoftDeleteModel):
    """Configurable leave categories (Annual, Casual, Sick, Unpaid, etc.)."""

    name = models.CharField(max_length=80, unique=True)
    code = models.CharField(max_length=20, unique=True)
    days_per_year = models.DecimalField(max_digits=5, decimal_places=1, default=12.0)
    is_paid = models.BooleanField(default=True)
    carry_forward = models.BooleanField(default=False)
    description = models.TextField(blank=True)

    class Meta:
        db_table = 'leave_types'
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.code})'


class LeaveBalance(TimeStampedModel):
    """Annual leave entitlement and usage per employee and leave type."""

    employee = models.ForeignKey(
        'employees.Employee', on_delete=models.CASCADE, related_name='leave_balances'
    )
    leave_type = models.ForeignKey(
        LeaveType, on_delete=models.CASCADE, related_name='balances'
    )
    year = models.PositiveIntegerField(db_index=True)
    allocated_days = models.DecimalField(max_digits=5, decimal_places=1, default=0.0)
    used_days = models.DecimalField(max_digits=5, decimal_places=1, default=0.0)

    class Meta:
        db_table = 'leave_balances'
        unique_together = ('employee', 'leave_type', 'year')

    @property
    def remaining_days(self):
        return max(0, float(self.allocated_days) - float(self.used_days))

    def __str__(self):
        return f'{self.employee.employee_id} - {self.leave_type.code} ({self.year}): {self.remaining_days}'


class LeaveRequest(TimeStampedModel):
    """Leave application with multi-stage approval status."""

    STATUS_CHOICES = [
        ('PENDING_MANAGER', 'Pending Manager'),
        ('PENDING_HR', 'Pending HR'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('CANCELLED', 'Cancelled'),
    ]

    employee = models.ForeignKey(
        'employees.Employee', on_delete=models.CASCADE, related_name='leave_requests'
    )
    leave_type = models.ForeignKey(
        LeaveType, on_delete=models.PROTECT, related_name='requests'
    )
    start_date = models.DateField(db_index=True)
    end_date = models.DateField(db_index=True)
    total_days = models.DecimalField(max_digits=5, decimal_places=1)
    is_half_day = models.BooleanField(default=False)
    reason = models.TextField()
    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default='PENDING_MANAGER', db_index=True)

    class Meta:
        db_table = 'leave_requests'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.employee.employee_id} {self.leave_type.code} ({self.start_date} to {self.end_date})'


class LeaveApproval(TimeStampedModel):
    """Audit trail of Manager / HR approval steps for a leave request."""

    leave_request = models.ForeignKey(
        LeaveRequest, on_delete=models.CASCADE, related_name='approvals'
    )
    approver = models.ForeignKey(
        'employees.Employee', on_delete=models.SET_NULL, null=True, related_name='leave_approvals'
    )
    stage = models.CharField(max_length=20, choices=[('MANAGER', 'Manager'), ('HR', 'HR')])
    decision = models.CharField(max_length=20, choices=[('APPROVED', 'Approved'), ('REJECTED', 'Rejected')])
    remarks = models.TextField(blank=True)

    class Meta:
        db_table = 'leave_approvals'
        ordering = ['created_at']

