from django.db import models
from apps.accounts.base import SoftDeleteModel


class Department(SoftDeleteModel):
    """Company organizational departments."""

    name = models.CharField(max_length=120, unique=True, db_index=True)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True)
    head = models.ForeignKey(
        'employees.Employee',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='headed_departments',
    )
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = 'departments'
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.code})'


class Designation(SoftDeleteModel):
    """Job titles/designations linked to departments."""

    title = models.CharField(max_length=120, db_index=True)
    department = models.ForeignKey(
        Department, on_delete=models.CASCADE, related_name='designations'
    )
    level = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        db_table = 'designations'
        unique_together = ('title', 'department')
        ordering = ['department__name', 'title']

    def __str__(self):
        return f'{self.title} - {self.department.name}'


class Shift(SoftDeleteModel):
    """Work shift schedules."""

    name = models.CharField(max_length=80, unique=True)
    start_time = models.TimeField()
    end_time = models.TimeField()
    grace_minutes = models.PositiveIntegerField(default=15)
    break_minutes = models.PositiveIntegerField(default=60)
    weekly_off_days = models.JSONField(default=list)  # e.g. ["SAT", "SUN"]
    department = models.ForeignKey(
        Department, on_delete=models.SET_NULL, null=True, blank=True, related_name='shifts'
    )
    is_default = models.BooleanField(default=False)

    class Meta:
        db_table = 'shifts'
        ordering = ['start_time']

    def __str__(self):
        return f'{self.name} ({self.start_time:%H:%M} - {self.end_time:%H:%M})'


class Holiday(SoftDeleteModel):
    """Company holiday calendar entries."""

    HOLIDAY_TYPE_CHOICES = [
        ('PUBLIC', 'Public Holiday'),
        ('COMPANY', 'Company Holiday'),
        ('OPTIONAL', 'Optional Holiday'),
    ]

    name = models.CharField(max_length=150)
    date = models.DateField(unique=True, db_index=True)
    holiday_type = models.CharField(max_length=20, choices=HOLIDAY_TYPE_CHOICES, default='PUBLIC')
    description = models.TextField(blank=True)
    is_optional = models.BooleanField(default=False)

    class Meta:
        db_table = 'holidays'
        ordering = ['date']

    def __str__(self):
        return f'{self.name} ({self.date})'

