import os
from django.core.exceptions import ValidationError
from django.db import models
from apps.accounts.base import SoftDeleteModel


def validate_document_file(value):
    ext = os.path.splitext(value.name)[1].lower()
    allowed = {'.pdf', '.doc', '.docx', '.png', '.jpg', '.jpeg', '.xlsx'}
    if ext not in allowed:
        raise ValidationError(f'Unsupported file type "{ext}". Allowed: {", ".join(sorted(allowed))}.')
    if value.size > 10 * 1024 * 1024:
        raise ValidationError('File size cannot exceed 10 MB.')


class EmployeeDocument(SoftDeleteModel):
    """Categorized HR & personal documents with expiry tracking."""

    CATEGORY_CHOICES = [
        ('OFFER_LETTER', 'Offer Letter'),
        ('APPOINTMENT_LETTER', 'Appointment Letter'),
        ('CONTRACT', 'Employment Contract'),
        ('ID_PROOF', 'Identity Document'),
        ('CERTIFICATE', 'Certificate'),
        ('OTHER', 'Other'),
    ]

    employee = models.ForeignKey(
        'employees.Employee', on_delete=models.CASCADE, related_name='documents'
    )
    title = models.CharField(max_length=180)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='OTHER', db_index=True)
    file = models.FileField(upload_to='documents/employees/', validators=[validate_document_file])
    expiry_date = models.DateField(null=True, blank=True, db_index=True)
    uploaded_by = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, related_name='uploaded_documents'
    )
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'employee_documents'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.employee.employee_id} - {self.title}'

