from rest_framework import serializers
from apps.attendance.models import Attendance, AttendanceCorrection


class AttendanceSerializer(serializers.ModelSerializer):
    employee_code = serializers.CharField(source='employee.employee_id', read_only=True)
    employee_name = serializers.CharField(source='employee.full_name', read_only=True)
    department_name = serializers.CharField(source='employee.department.name', read_only=True)
    on_break = serializers.SerializerMethodField()

    class Meta:
        model = Attendance
        fields = [
            'id', 'employee', 'employee_code', 'employee_name', 'department_name',
            'date', 'check_in', 'check_out', 'break_start', 'break_minutes', 'on_break',
            'working_hours', 'overtime_hours', 'status', 'is_late', 'is_early_departure',
            'notes', 'created_at', 'updated_at',
        ]

    def get_on_break(self, obj):
        return bool(obj.break_start and not obj.check_out)


class AttendanceCorrectionSerializer(serializers.ModelSerializer):
    employee_code = serializers.CharField(source='employee.employee_id', read_only=True)
    employee_name = serializers.CharField(source='employee.full_name', read_only=True)
    reviewed_by_name = serializers.CharField(source='reviewed_by.full_name', read_only=True)

    class Meta:
        model = AttendanceCorrection
        fields = [
            'id', 'employee', 'employee_code', 'employee_name', 'attendance',
            'date', 'requested_check_in', 'requested_check_out', 'reason',
            'status', 'reviewed_by', 'reviewed_by_name', 'review_remarks', 'created_at',
        ]
        read_only_fields = ['employee', 'status', 'reviewed_by', 'review_remarks']

