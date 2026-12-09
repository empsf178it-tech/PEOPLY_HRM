from django.db import models
from apps.accounts.base import TimeStampedModel


class EmployeeGoal(TimeStampedModel):
    """Employee KPIs and goals for a review cycle."""

    STATUS_CHOICES = [
        ('NOT_STARTED', 'Not Started'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
    ]

    employee = models.ForeignKey(
        'employees.Employee', on_delete=models.CASCADE, related_name='goals'
    )
    title = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    kpi_metric = models.CharField(max_length=150, blank=True)
    target_date = models.DateField()
    progress_percent = models.PositiveSmallIntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='IN_PROGRESS', db_index=True)

    class Meta:
        db_table = 'employee_goals'
        ordering = ['target_date']


class PerformanceReview(TimeStampedModel):
    """Periodic performance evaluations with ratings and manager feedback."""

    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('SUBMITTED', 'Submitted'),
        ('COMPLETED', 'Completed'),
    ]

    employee = models.ForeignKey(
        'employees.Employee', on_delete=models.CASCADE, related_name='performance_reviews'
    )
    reviewer = models.ForeignKey(
        'employees.Employee', on_delete=models.SET_NULL, null=True, related_name='conducted_reviews'
    )
    review_period = models.CharField(max_length=60, db_index=True)  # e.g. Q4 2026 / Annual 2026
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=4.0)  # 1.0 to 5.0
    strengths = models.TextField(blank=True)
    areas_of_improvement = models.TextField(blank=True)
    manager_feedback = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='COMPLETED', db_index=True)

    class Meta:
        db_table = 'performance_reviews'
        ordering = ['-created_at']

