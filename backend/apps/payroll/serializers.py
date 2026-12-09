from rest_framework import serializers
from apps.payroll.models import PayrollRecord, Payslip, SalaryComponent, SalaryStructure


class SalaryComponentSerializer(serializers.ModelSerializer):
    class Meta:
        model = SalaryComponent
        fields = ['id', 'structure', 'name', 'component_type', 'amount', 'is_percentage']


class SalaryStructureSerializer(serializers.ModelSerializer):
    employee_code = serializers.CharField(source='employee.employee_id', read_only=True)
    employee_name = serializers.CharField(source='employee.full_name', read_only=True)
    department_name = serializers.CharField(source='employee.department.name', read_only=True)
    gross_monthly = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    components = SalaryComponentSerializer(many=True, read_only=True)

    class Meta:
        model = SalaryStructure
        fields = [
            'id', 'employee', 'employee_code', 'employee_name', 'department_name',
            'basic_salary', 'hra', 'conveyance_allowance', 'medical_allowance',
            'special_allowance', 'pf_applicable', 'esi_applicable', 'pt_applicable',
            'effective_from', 'revision_notes', 'gross_monthly', 'components',
            'created_at', 'updated_at',
        ]


class PayrollRecordSerializer(serializers.ModelSerializer):
    employee_code = serializers.CharField(source='employee.employee_id', read_only=True)
    employee_name = serializers.CharField(source='employee.full_name', read_only=True)
    department_name = serializers.CharField(source='employee.department.name', read_only=True)
    payslip_number = serializers.CharField(source='payslip.payslip_number', read_only=True)

    class Meta:
        model = PayrollRecord
        fields = '__all__'


class PayslipSerializer(serializers.ModelSerializer):
    payroll = PayrollRecordSerializer(source='payroll_record', read_only=True)

    class Meta:
        model = Payslip
        fields = ['id', 'payslip_number', 'generated_at', 'payroll']

