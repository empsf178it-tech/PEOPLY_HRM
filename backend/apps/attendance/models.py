from django.db import models
from apps.accounts.base import TimeStampedModel


class Attendance(TimeStampedModel):
    """Daily attendance log per employee with calculated hours & policy flags."""

    STATUS_CHOICES = [
        ('PRESENT', 'Present'),
        ('LATE', 'Late'),
        ('HALF_DAY', 'Half Day'),
        ('ABSENT', 'Absent'),
        ('ON_LEAVE', 'On Leave'),
        ('HOLIDAY', 'Holiday'),
    ]

    employee = models.ForeignKey(
        'employees.Employee', on_delete=models.CASCADE, related_name='attendances'
    )
    date = models.DateField(db_index=True)
    check_in = models.DateTimeField(null=True, blank=True)
    check_out = models.DateTimeField(null=True, blank=True)
    break_start = models.DateTimeField(null=True, blank=True)
    break_minutes = models.PositiveIntegerField(default=0)
    working_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    overtime_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PRESENT', db_index=True)
    is_late = models.BooleanField(default=False)
    is_early_departure = models.BooleanField(default=False)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'attendance'
        unique_together = ('employee', 'date')
        ordering = ['-date', 'employee__employee_id']
        indexes = [
            models.Index(fields=['date', 'status']),
        ]

    def __str__(self):
        return f'{self.employee.employee_id} - {self.date} ({self.status})'


class AttendanceCorrection(TimeStampedModel):
    """Employee-submitted attendance regularization/correction requests."""

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]

    employee = models.ForeignKey(
        'employees.Employee', on_delete=models.CASCADE, related_name='attendance_corrections'
    )
    attendance = models.ForeignKey(
        Attendance, on_delete=models.SET_NULL, null=True, blank=True, related_name='corrections'
    )
    date = models.DateField(db_index=True)
    requested_check_in = models.DateTimeField()
    requested_check_out = models.DateTimeField()
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING', db_index=True)
    reviewed_by = models.ForeignKey(
        'employees.Employee', on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_corrections'
    )
    review_remarks = models.TextField(blank=True)

    class Meta:
        db_table = 'attendance_corrections'
        ordering = ['-created_at']

    def __str__(self):
        return f'Correction {self.employee.employee_id} ({self.date}) - {self.status}'

