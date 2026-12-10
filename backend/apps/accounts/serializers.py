import re
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers


def validate_strong_password(value):
    if len(value) < 8:
        raise serializers.ValidationError('Password must be at least 8 characters long.')
    if not re.search(r'[A-Z]', value):
        raise serializers.ValidationError('Password must include at least one uppercase letter (A-Z).')
    if not re.search(r'[a-z]', value):
        raise serializers.ValidationError('Password must include at least one lowercase letter (a-z).')
    if not re.search(r'[^A-Za-z0-9]', value):
        raise serializers.ValidationError('Password must include at least one special character (e.g. !@#$%^&*).')
    validate_password(value)
    return value
from rest_framework_simplejwt.tokens import RefreshToken
from apps.accounts.models import (
    AuditLog,
    CompanySettings,
    Permission,
    Role,
    RolePermission,
    User,
)


class RoleSerializer(serializers.ModelSerializer):
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = Role
        fields = ['id', 'name', 'display_name', 'description', 'permissions']

    def get_permissions(self, obj):
        return list(
            obj.role_permissions.select_related('permission').values_list('permission__code', flat=True)
        )


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ['id', 'code', 'name', 'module', 'description']


class UserSerializer(serializers.ModelSerializer):
    role_name = serializers.CharField(source='role.name', read_only=True)
    role_display = serializers.CharField(source='role.display_name', read_only=True)
    employee_id = serializers.SerializerMethodField()
    employee_code = serializers.SerializerMethodField()
    department_name = serializers.SerializerMethodField()
    avatar_url = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'email', 'full_name', 'role', 'role_name', 'role_display',
            'is_active', 'theme_preference', 'last_login', 'created_at',
            'employee_id', 'employee_code', 'department_name', 'avatar_url',
        ]
        read_only_fields = ['id', 'last_login', 'created_at']

    def get_employee_id(self, obj):
        emp = getattr(obj, 'employee_profile', None)
        return emp.id if emp else None

    def get_employee_code(self, obj):
        emp = getattr(obj, 'employee_profile', None)
        return emp.employee_id if emp else None

    def get_department_name(self, obj):
        emp = getattr(obj, 'employee_profile', None)
        return emp.department.name if emp and emp.department else None

    def get_avatar_url(self, obj):
        emp = getattr(obj, 'employee_profile', None)
        if emp and emp.profile_photo:
            request = self.context.get('request')
            return request.build_absolute_uri(emp.profile_photo.url) if request else emp.profile_photo.url
        return None


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ['id', 'email', 'full_name', 'role', 'password', 'is_active']

    def create(self, validated_data):
        password = validated_data.pop('password')
        return User.objects.create_user(password=password, **validated_data)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs.get('email', '').strip().lower()
        password = attrs.get('password', '')
        user = authenticate(username=email, password=password)
        if not user:
            raise serializers.ValidationError('Invalid email or password.')
        if not user.is_active:
            raise serializers.ValidationError('Your account is deactivated. Contact HR/Admin.')
        refresh = RefreshToken.for_user(user)
        return {
            'user': user,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        }


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)

    def validate_new_password(self, value):
        return validate_strong_password(value)


class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()


class VerifyOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.CharField(max_length=6, min_length=6)


class ResetPasswordSerializer(serializers.Serializer):
    token = serializers.UUIDField(required=False)
    email = serializers.EmailField(required=False)
    otp = serializers.CharField(max_length=6, min_length=6, required=False)
    new_password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        has_token = bool(attrs.get('token'))
        has_otp = bool(attrs.get('otp') and attrs.get('email'))
        if not has_token and not has_otp:
            raise serializers.ValidationError('Provide either a reset token or email with 6-digit OTP.')
        return attrs

    def validate_new_password(self, value):
        return validate_strong_password(value)


class CompanySettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanySettings
        fields = '__all__'


class AuditLogSerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source='user.email', read_only=True)
    user_name = serializers.CharField(source='user.full_name', read_only=True)

    class Meta:
        model = AuditLog
        fields = ['id', 'user', 'user_email', 'user_name', 'action', 'module', 'target_id', 'description', 'ip_address', 'created_at']

