from django.conf import settings
from django.db import models
from apps.accounts.base import SoftDeleteModel, TimeStampedModel


class Notification(TimeStampedModel):
    """In-app notifications per user."""

    CATEGORY_CHOICES = [
        ('LEAVE', 'Leave'),
        ('ATTENDANCE', 'Attendance'),
        ('PAYROLL', 'Payroll'),
        ('RECRUITMENT', 'Recruitment'),
        ('PERFORMANCE', 'Performance'),
        ('ANNOUNCEMENT', 'Announcement'),
        ('SYSTEM', 'System'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications'
    )
    title = models.CharField(max_length=180)
    message = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='SYSTEM', db_index=True)
    is_read = models.BooleanField(default=False, db_index=True)
    link = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']


class Announcement(SoftDeleteModel):
    """Company-wide or department-specific announcements."""

    PRIORITY_CHOICES = [
        ('LOW', 'Low'),
        ('NORMAL', 'Normal'),
        ('HIGH', 'High'),
    ]

    title = models.CharField(max_length=200)
    content = models.TextField()
    priority = models.CharField(max_length=15, choices=PRIORITY_CHOICES, default='NORMAL')
    department = models.ForeignKey(
        'departments.Department', on_delete=models.SET_NULL, null=True, blank=True, related_name='announcements'
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='announcements'
    )
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = 'announcements'
        ordering = ['-created_at']

