from django.db import transaction
from rest_framework import serializers
from apps.accounts.models import Role, User
from apps.accounts.permissions import get_user_role
from apps.employees.models import Employee, ReportingRelationship


class EmployeeDirectorySerializer(serializers.ModelSerializer):
    """Non-confidential directory view for general authenticated users."""

    department_name = serializers.CharField(source='department.name', read_only=True)
    designation_title = serializers.CharField(source='designation.title', read_only=True)
    manager_name = serializers.CharField(source='reporting_manager.full_name', read_only=True)
    shift_name = serializers.CharField(source='shift.name', read_only=True)

    class Meta:
        model = Employee
        fields = [
            'id', 'employee_id', 'full_name', 'email', 'phone', 'profile_photo',
            'department', 'department_name', 'designation', 'designation_title',
            'reporting_manager', 'manager_name', 'shift', 'shift_name',
            'joining_date', 'employment_type', 'employment_status',
        ]


class EmployeeDetailSerializer(serializers.ModelSerializer):
    """Full employee profile including confidential fields when authorized."""

    department_name = serializers.CharField(source='department.name', read_only=True)
    designation_title = serializers.CharField(source='designation.title', read_only=True)
    manager_name = serializers.CharField(source='reporting_manager.full_name', read_only=True)
    shift_name = serializers.CharField(source='shift.name', read_only=True)
    role_name = serializers.SerializerMethodField()
    create_user_account = serializers.BooleanField(write_only=True, required=False, default=True)
    user_role = serializers.ChoiceField(
        choices=[r[0] for r in Role.ROLE_CHOICES],
        write_only=True,
        required=False,
        default=Role.EMPLOYEE,
    )
    initial_password = serializers.CharField(write_only=True, required=False, default='Peoply@123')

    class Meta:
        model = Employee
        fields = [
            'id', 'user', 'employee_id', 'full_name', 'email', 'phone', 'address',
            'date_of_birth', 'gender', 'profile_photo',
            'department', 'department_name', 'designation', 'designation_title',
            'reporting_manager', 'manager_name', 'shift', 'shift_name',
            'joining_date', 'offboarding_date', 'offboarding_reason',
            'employment_type', 'employment_status',
            'emergency_contact_name', 'emergency_contact_relation', 'emergency_contact_phone',
            'bank_name', 'bank_account_number', 'bank_ifsc_code', 'pan_number', 'uan_number',
            'role_name', 'create_user_account', 'user_role', 'initial_password',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']

    def get_role_name(self, obj):
        return obj.user.role_name if obj.user else None

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            role = get_user_role(request.user)
            is_self = instance.user_id == request.user.id
            if role not in (Role.SUPER_ADMIN, Role.HR_ADMIN) and not is_self:
                for secret_field in (
                    'bank_name', 'bank_account_number', 'bank_ifsc_code',
                    'pan_number', 'uan_number', 'date_of_birth', 'address',
                ):
                    data.pop(secret_field, None)
        return data

    @transaction.atomic
    def create(self, validated_data):
        create_user = validated_data.pop('create_user_account', True)
        role_code = validated_data.pop('user_role', Role.EMPLOYEE)
        password = validated_data.pop('initial_password', 'Peoply@123')

        user = None
        if create_user:
            role_obj, _ = Role.objects.get_or_create(
                name=role_code, defaults={'display_name': role_code.replace('_', ' ').title()}
            )
            user, created = User.objects.get_or_create(
                email=validated_data['email'].lower(),
                defaults={
                    'full_name': validated_data['full_name'],
                    'role': role_obj,
                    'is_active': validated_data.get('employment_status', 'ACTIVE') != 'OFFBOARDED',
                },
            )
            if created:
                user.set_password(password)
                user.save()

        employee = Employee.objects.create(user=user, **validated_data)
        if employee.reporting_manager:
            ReportingRelationship.objects.create(
                employee=employee,
                manager=employee.reporting_manager,
                relationship_type='PRIMARY',
                effective_from=employee.joining_date,
            )
        return employee


class ReportingRelationshipSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.full_name', read_only=True)
    manager_name = serializers.CharField(source='manager.full_name', read_only=True)

    class Meta:
        model = ReportingRelationship
        fields = '__all__'

