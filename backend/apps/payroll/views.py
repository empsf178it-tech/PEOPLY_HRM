import calendar
from decimal import Decimal
from io import BytesIO
from django.db import transaction
from django.db.models import Sum
from django.http import HttpResponse
from django.utils import timezone
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.models import CompanySettings, Role
from apps.accounts.permissions import IsHRAdminOrSuperAdmin, get_user_role
from apps.accounts.utils import log_audit
from apps.attendance.models import Attendance
from apps.employees.models import Employee
from apps.notifications.models import Notification
from apps.payroll.models import PayrollRecord, Payslip, SalaryComponent, SalaryStructure
from apps.payroll.serializers import (
    PayrollRecordSerializer,
    PayslipSerializer,
    SalaryComponentSerializer,
    SalaryStructureSerializer,
)


def _estimate_monthly_tds(gross_monthly):
    annual = gross_monthly * Decimal('12')
    if annual <= Decimal('700000'):
        return Decimal('0.00')
    taxable = annual - Decimal('75000')  # Standard deduction
    if taxable <= Decimal('1000000'):
        annual_tax = (taxable - Decimal('300000')) * Decimal('0.05')
    else:
        annual_tax = Decimal('35000') + (taxable - Decimal('1000000')) * Decimal('0.15')
    return max(Decimal('0.00'), (annual_tax / Decimal('12')).quantize(Decimal('0.01')))


class SalaryStructureViewSet(viewsets.ModelViewSet):
    queryset = SalaryStructure.objects.select_related('employee__department').prefetch_related('components').all()
    serializer_class = SalaryStructureSerializer
    permission_classes = [IsHRAdminOrSuperAdmin]
    search_fields = ['employee__employee_id', 'employee__full_name']


class SalaryComponentViewSet(viewsets.ModelViewSet):
    queryset = SalaryComponent.objects.select_related('structure__employee').all()
    serializer_class = SalaryComponentSerializer
    permission_classes = [IsHRAdminOrSuperAdmin]


class PayrollRecordViewSet(viewsets.ModelViewSet):
    queryset = PayrollRecord.objects.select_related('employee__department', 'payslip').all()
    serializer_class = PayrollRecordSerializer
    filterset_fields = ['month', 'year', 'status', 'employee', 'employee__department']
    search_fields = ['employee__employee_id', 'employee__full_name']

    def get_permissions(self):
        if self.action in ('list', 'retrieve', 'download_payslip'):
            return [IsAuthenticated()]
        return [IsHRAdminOrSuperAdmin()]

    def get_queryset(self):
        qs = super().get_queryset()
        role = get_user_role(self.request.user)
        if role in (Role.SUPER_ADMIN, Role.HR_ADMIN):
            return qs
        emp = getattr(self.request.user, 'employee_profile', None)
        if emp:
            return qs.filter(employee=emp)
        return qs.none()

    @action(detail=False, methods=['post'])
    @transaction.atomic
    def process_payroll(self, request):
        month = int(request.data.get('month', timezone.localdate().month))
        year = int(request.data.get('year', timezone.localdate().year))
        bonuses_map = request.data.get('bonuses', {})  # optional {emp_id: amount}

        settings_obj, _ = CompanySettings.objects.get_or_create(
            pk=1, defaults={'working_days': ['MON', 'TUE', 'WED', 'THU', 'FRI']}
        )
        _, num_days = calendar.monthrange(year, month)
        working_days = 22

        structures = SalaryStructure.objects.select_related('employee').filter(
            employee__employment_status='ACTIVE', employee__is_deleted=False
        )
        processed = []
        for s in structures:
            emp = s.employee
            ot_agg = Attendance.objects.filter(
                employee=emp, date__month=month, date__year=year
            ).aggregate(total_ot=Sum('overtime_hours'))
            ot_hours = ot_agg['total_ot'] or Decimal('0.00')
            present_count = Attendance.objects.filter(
                employee=emp, date__month=month, date__year=year,
                status__in=['PRESENT', 'LATE', 'HALF_DAY', 'ON_LEAVE']
            ).count()
            present_days = Decimal(str(present_count)) if present_count > 0 else Decimal(str(working_days))

            hourly_rate = (s.basic_salary / Decimal(str(working_days * 8))).quantize(Decimal('0.01'))
            overtime_pay = (ot_hours * hourly_rate * Decimal('1.5')).quantize(Decimal('0.01'))
            bonus = Decimal(str(bonuses_map.get(str(emp.id), 0)))
            allowances = s.total_allowances
            gross = (s.basic_salary + allowances + bonus + overtime_pay).quantize(Decimal('0.01'))

            pf = (s.basic_salary * (settings_obj.pf_employee_rate / Decimal('100'))).quantize(Decimal('0.01')) if s.pf_applicable else Decimal('0.00')
            esi = (gross * (settings_obj.esi_employee_rate / Decimal('100'))).quantize(Decimal('0.01')) if (s.esi_applicable and gross <= settings_obj.esi_salary_limit) else Decimal('0.00')
            pt = settings_obj.professional_tax_amount if (s.pt_applicable and gross > Decimal('15000')) else Decimal('0.00')
            tds = _estimate_monthly_tds(gross) if settings_obj.tds_enabled else Decimal('0.00')

            total_ded = (pf + esi + pt + tds).quantize(Decimal('0.01'))
            net = max(Decimal('0.00'), gross - total_ded)

            record, _ = PayrollRecord.objects.update_or_create(
                employee=emp,
                month=month,
                year=year,
                defaults={
                    'working_days': working_days,
                    'present_days': present_days,
                    'overtime_hours': ot_hours,
                    'basic_salary': s.basic_salary,
                    'total_allowances': allowances,
                    'bonuses': bonus,
                    'overtime_pay': overtime_pay,
                    'gross_salary': gross,
                    'pf_deduction': pf,
                    'esi_deduction': esi,
                    'professional_tax': pt,
                    'tds_deduction': tds,
                    'total_deductions': total_ded,
                    'net_salary': net,
                    'status': 'PROCESSED',
                },
            )
            Payslip.objects.get_or_create(
                payroll_record=record,
                defaults={'payslip_number': f'PSL-{year}{month:02d}-{emp.employee_id}'},
            )
            processed.append(record)

        log_audit(request.user, 'PAYROLL_PROCESS', 'payroll', f'Processed payroll for {month:02d}/{year} ({len(processed)} employees).', request=request)
        return Response({
            'success': True,
            'processed_count': len(processed),
            'records': PayrollRecordSerializer(processed, many=True).data,
        })

    @action(detail=True, methods=['post'])
    def mark_paid(self, request, pk=None):
        record = self.get_object()
        record.status = 'PAID'
        record.paid_on = timezone.localdate()
        record.save(update_fields=['status', 'paid_on', 'updated_at'])
        if record.employee.user:
            Notification.objects.create(
                user=record.employee.user,
                title='Salary Credited',
                message=f'Your payslip for {record.month:02d}/{record.year} (Net: ₹{record.net_salary}) is ready.',
                category='PAYROLL',
            )
        return Response(PayrollRecordSerializer(record).data)

    @action(detail=True, methods=['get'])
    def download_payslip(self, request, pk=None):
        record = self.get_object()
        payslip, _ = Payslip.objects.get_or_create(
            payroll_record=record,
            defaults={'payslip_number': f'PSL-{record.year}{record.month:02d}-{record.employee.employee_id}'},
        )
        company, _ = CompanySettings.objects.get_or_create(
            pk=1, defaults={'working_days': ['MON', 'TUE', 'WED', 'THU', 'FRI']}
        )

        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=18 * mm, leftMargin=18 * mm, topMargin=18 * mm, bottomMargin=18 * mm)
        styles = getSampleStyleSheet()
        elements = []

        elements.append(Paragraph(f'<b>{company.company_name}</b>', styles['Title']))
        elements.append(Paragraph(f'{company.tagline} | {company.address}', styles['Normal']))
        elements.append(Spacer(1, 6 * mm))
        elements.append(Paragraph(f'<b>PAYSLIP — {calendar.month_name[record.month]} {record.year}</b> (Ref: {payslip.payslip_number})', styles['Heading2']))
        elements.append(Spacer(1, 4 * mm))

        emp = record.employee
        meta_data = [
            ['Employee ID', emp.employee_id, 'Name', emp.full_name],
            ['Department', emp.department.name if emp.department else '-', 'Designation', emp.designation.title if emp.designation else '-'],
            ['Joining Date', str(emp.joining_date), 'Paid Days', f'{record.present_days} / {record.working_days}'],
            ['PAN', emp.pan_number or '-', 'UAN', emp.uan_number or '-'],
        ]
        meta_table = Table(meta_data, colWidths=[32 * mm, 55 * mm, 32 * mm, 55 * mm])
        meta_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E8EDE8')),
            ('BACKGROUND', (2, 0), (2, -1), colors.HexColor('#E8EDE8')),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CCCCCC')),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('PADDING', (0, 0), (-1, -1), 5),
        ]))
        elements.append(meta_table)
        elements.append(Spacer(1, 6 * mm))

        fin_data = [
            ['Earnings', 'Amount (INR)', 'Deductions', 'Amount (INR)'],
            ['Basic Salary', f'{record.basic_salary:,.2f}', 'Provident Fund (PF)', f'{record.pf_deduction:,.2f}'],
            ['Allowances', f'{record.total_allowances:,.2f}', 'ESI', f'{record.esi_deduction:,.2f}'],
            ['Bonuses', f'{record.bonuses:,.2f}', 'Professional Tax (PT)', f'{record.professional_tax:,.2f}'],
            ['Overtime Pay', f'{record.overtime_pay:,.2f}', 'TDS', f'{record.tds_deduction:,.2f}'],
            ['', '', 'Other Deductions', f'{record.other_deductions:,.2f}'],
            ['Gross Salary', f'{record.gross_salary:,.2f}', 'Total Deductions', f'{record.total_deductions:,.2f}'],
            ['NET PAYABLE', f'INR {record.net_salary:,.2f}', 'Status', record.status],
        ]
        fin_table = Table(fin_data, colWidths=[45 * mm, 42 * mm, 45 * mm, 42 * mm])
        fin_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#193B35')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#F7F6F2')),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CCCCCC')),
            ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
            ('ALIGN', (3, 1), (3, -1), 'RIGHT'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('PADDING', (0, 0), (-1, -1), 6),
        ]))
        elements.append(fin_table)
        elements.append(Spacer(1, 8 * mm))
        elements.append(Paragraph('This is a computer-generated payslip from PEOPLY HRMS.', styles['Italic']))

        doc.build(elements)
        buffer.seek(0)
        response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{payslip.payslip_number}.pdf"'
        return response


class PayslipViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Payslip.objects.select_related('payroll_record__employee__department').all()
    serializer_class = PayslipSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        role = get_user_role(self.request.user)
        if role in (Role.SUPER_ADMIN, Role.HR_ADMIN):
            return qs
        emp = getattr(self.request.user, 'employee_profile', None)
        if emp:
            return qs.filter(payroll_record__employee=emp)
        return qs.none()

