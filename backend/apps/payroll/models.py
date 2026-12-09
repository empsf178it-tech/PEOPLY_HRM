from django.db import models
from apps.accounts.base import TimeStampedModel


class SalaryStructure(TimeStampedModel):
    """Employee compensation structure with statutory applicability flags."""

    employee = models.OneToOneField(
        'employees.Employee', on_delete=models.CASCADE, related_name='salary_structure'
    )
    basic_salary = models.DecimalField(max_digits=12, decimal_places=2)
    hra = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    conveyance_allowance = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    medical_allowance = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    special_allowance = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    pf_applicable = models.BooleanField(default=True)
    esi_applicable = models.BooleanField(default=False)
    pt_applicable = models.BooleanField(default=True)
    effective_from = models.DateField()
    revision_notes = models.TextField(blank=True)

    class Meta:
        db_table = 'salary_structures'
        ordering = ['employee__employee_id']

    @property
    def total_allowances(self):
        return self.hra + self.conveyance_allowance + self.medical_allowance + self.special_allowance

    @property
    def gross_monthly(self):
        return self.basic_salary + self.total_allowances

    def __str__(self):
        return f'{self.employee.employee_id} Salary Structure (₹{self.gross_monthly})'


class SalaryComponent(TimeStampedModel):
    """Additional custom earning/deduction components on a salary structure."""

    structure = models.ForeignKey(
        SalaryStructure, on_delete=models.CASCADE, related_name='components'
    )
    name = models.CharField(max_length=100)
    component_type = models.CharField(
        max_length=15, choices=[('EARNING', 'Earning'), ('DEDUCTION', 'Deduction')]
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    is_percentage = models.BooleanField(default=False)

    class Meta:
        db_table = 'salary_components'


class PayrollRecord(TimeStampedModel):
    """Monthly processed payroll record per employee."""

    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('PROCESSED', 'Processed'),
        ('PAID', 'Paid'),
    ]

    employee = models.ForeignKey(
        'employees.Employee', on_delete=models.CASCADE, related_name='payroll_records'
    )
    month = models.PositiveSmallIntegerField(db_index=True)
    year = models.PositiveIntegerField(db_index=True)
    working_days = models.PositiveSmallIntegerField(default=22)
    present_days = models.DecimalField(max_digits=5, decimal_places=1, default=22.0)
    overtime_hours = models.DecimalField(max_digits=6, decimal_places=2, default=0.00)

    basic_salary = models.DecimalField(max_digits=12, decimal_places=2)
    total_allowances = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    bonuses = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    overtime_pay = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    gross_salary = models.DecimalField(max_digits=12, decimal_places=2)

    pf_deduction = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    esi_deduction = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    professional_tax = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    tds_deduction = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    other_deductions = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    total_deductions = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    net_salary = models.DecimalField(max_digits=12, decimal_places=2)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PROCESSED', db_index=True)
    paid_on = models.DateField(null=True, blank=True)

    class Meta:
        db_table = 'payroll_records'
        unique_together = ('employee', 'month', 'year')
        ordering = ['-year', '-month', 'employee__employee_id']

    def __str__(self):
        return f'{self.employee.employee_id} {self.month:02d}/{self.year} - ₹{self.net_salary}'


class Payslip(TimeStampedModel):
    """Generated payslip reference linked to a PayrollRecord."""

    payroll_record = models.OneToOneField(
        PayrollRecord, on_delete=models.CASCADE, related_name='payslip'
    )
    payslip_number = models.CharField(max_length=40, unique=True)
    generated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'payslips'
        ordering = ['-generated_at']

    def __str__(self):
        return self.payslip_number
