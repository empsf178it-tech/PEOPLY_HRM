from django.db import models
from apps.accounts.base import SoftDeleteModel, TimeStampedModel


class JobOpening(SoftDeleteModel):
    """Open job requisitions."""

    STATUS_CHOICES = [
        ('OPEN', 'Open'),
        ('ON_HOLD', 'On Hold'),
        ('CLOSED', 'Closed'),
    ]

    title = models.CharField(max_length=150, db_index=True)
    department = models.ForeignKey(
        'departments.Department', on_delete=models.CASCADE, related_name='job_openings'
    )
    designation = models.ForeignKey(
        'departments.Designation', on_delete=models.SET_NULL, null=True, blank=True
    )
    employment_type = models.CharField(max_length=25, default='FULL_TIME')
    positions_count = models.PositiveSmallIntegerField(default=1)
    location = models.CharField(max_length=120, default='Bengaluru / Hybrid')
    experience_required = models.CharField(max_length=60, blank=True)
    salary_range = models.CharField(max_length=80, blank=True)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='OPEN', db_index=True)
    closing_date = models.DateField(null=True, blank=True)

    class Meta:
        db_table = 'job_openings'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} ({self.department.name})'


class Candidate(SoftDeleteModel):
    """Job applicants in the recruitment pipeline."""

    STAGE_CHOICES = [
        ('APPLIED', 'Applied'),
        ('SCREENING', 'Screening'),
        ('INTERVIEW', 'Interview'),
        ('OFFERED', 'Offered'),
        ('SELECTED', 'Selected'),
        ('REJECTED', 'Rejected'),
        ('CONVERTED', 'Converted to Employee'),
    ]

    job_opening = models.ForeignKey(
        JobOpening, on_delete=models.CASCADE, related_name='candidates'
    )
    full_name = models.CharField(max_length=150, db_index=True)
    email = models.EmailField(db_index=True)
    phone = models.CharField(max_length=25)
    resume = models.FileField(upload_to='recruitment/resumes/', null=True, blank=True)
    source = models.CharField(max_length=60, default='Careers Portal')
    stage = models.CharField(max_length=20, choices=STAGE_CHOICES, default='APPLIED', db_index=True)
    notes = models.TextField(blank=True)
    converted_employee = models.OneToOneField(
        'employees.Employee', on_delete=models.SET_NULL, null=True, blank=True, related_name='candidate_source'
    )

    class Meta:
        db_table = 'candidates'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.full_name} - {self.job_opening.title}'


class Interview(TimeStampedModel):
    """Scheduled candidate interviews."""

    STATUS_CHOICES = [
        ('SCHEDULED', 'Scheduled'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]

    candidate = models.ForeignKey(
        Candidate, on_delete=models.CASCADE, related_name='interviews'
    )
    interviewer = models.ForeignKey(
        'employees.Employee', on_delete=models.SET_NULL, null=True, related_name='interviews_conducted'
    )
    scheduled_at = models.DateTimeField(db_index=True)
    mode = models.CharField(max_length=30, choices=[('VIDEO', 'Video'), ('IN_PERSON', 'In Person'), ('PHONE', 'Phone')], default='VIDEO')
    meeting_link = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='SCHEDULED')
    feedback = models.TextField(blank=True)
    rating = models.PositiveSmallIntegerField(null=True, blank=True)

    class Meta:
        db_table = 'interviews'
        ordering = ['scheduled_at']

