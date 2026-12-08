from rest_framework import serializers
from apps.departments.models import Department, Designation, Holiday, Shift


class DepartmentSerializer(serializers.ModelSerializer):
    head_name = serializers.CharField(source='head.full_name', read_only=True)
    employee_count = serializers.SerializerMethodField()
    designation_count = serializers.SerializerMethodField()

    class Meta:
        model = Department
        fields = [
            'id', 'name', 'code', 'description', 'head', 'head_name',
            'is_active', 'employee_count', 'designation_count', 'created_at', 'updated_at',
        ]

    def get_employee_count(self, obj):
        return obj.employees.filter(is_deleted=False, employment_status='ACTIVE').count()

    def get_designation_count(self, obj):
        return obj.designations.filter(is_deleted=False).count()


class DesignationSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source='department.name', read_only=True)

    class Meta:
        model = Designation
        fields = [
            'id', 'title', 'department', 'department_name', 'level',
            'description', 'created_at', 'updated_at',
        ]


class ShiftSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source='department.name', read_only=True)
    employee_count = serializers.SerializerMethodField()

    class Meta:
        model = Shift
        fields = [
            'id', 'name', 'start_time', 'end_time', 'grace_minutes', 'break_minutes',
            'weekly_off_days', 'department', 'department_name', 'is_default',
            'employee_count', 'created_at',
        ]

    def get_employee_count(self, obj):
        return obj.employees.filter(is_deleted=False).count()


class HolidaySerializer(serializers.ModelSerializer):
    class Meta:
        model = Holiday
        fields = ['id', 'name', 'date', 'holiday_type', 'description', 'is_optional', 'created_at']

