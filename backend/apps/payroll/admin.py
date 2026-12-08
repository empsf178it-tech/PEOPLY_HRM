from django.contrib import admin
from apps.payroll.models import PayrollRecord, Payslip, SalaryComponent, SalaryStructure

admin.site.register([SalaryStructure, SalaryComponent, PayrollRecord, Payslip])

