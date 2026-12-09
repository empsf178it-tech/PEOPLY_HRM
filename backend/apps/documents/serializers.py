from django.utils import timezone
from rest_framework import serializers
from apps.documents.models import EmployeeDocument


class EmployeeDocumentSerializer(serializers.ModelSerializer):
    employee_code = serializers.CharField(source='employee.employee_id', read_only=True)
    employee_name = serializers.CharField(source='employee.full_name', read_only=True)
    uploaded_by_name = serializers.CharField(source='uploaded_by.full_name', read_only=True)
    is_expired = serializers.SerializerMethodField()

    class Meta:
        model = EmployeeDocument
        fields = [
            'id', 'employee', 'employee_code', 'employee_name', 'title',
            'category', 'file', 'expiry_date', 'is_expired',
            'uploaded_by', 'uploaded_by_name', 'notes', 'created_at',
        ]
        read_only_fields = ['uploaded_by']

    def get_is_expired(self, obj):
        if obj.expiry_date:
            return obj.expiry_date < timezone.localdate()
        return False

