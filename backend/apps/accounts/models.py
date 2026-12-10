import uuid
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from apps.accounts.base import TimeStampedModel


class Role(TimeStampedModel):
    """System roles for role-based access control."""

    SUPER_ADMIN = 'SUPER_ADMIN'
    HR_ADMIN = 'HR_ADMIN'
    MANAGER = 'MANAGER'
    EMPLOYEE = 'EMPLOYEE'

    ROLE_CHOICES = [
        (SUPER_ADMIN, 'Super Admin'),
        (HR_ADMIN, 'HR Admin'),
        (MANAGER, 'Manager'),
        (EMPLOYEE, 'Employee'),
    ]

    name = models.CharField(max_length=30, choices=ROLE_CHOICES, unique=True, db_index=True)
    display_name = models.CharField(max_length=60)
    description = models.TextField(blank=True)

    class Meta:
        db_table = 'roles'
        ordering = ['id']

    def __str__(self):
        return self.display_name


class Permission(TimeStampedModel):
    """Granular permission codes assigned to roles."""

    code = models.CharField(max_length=80, unique=True, db_index=True)
    name = models.CharField(max_length=120)
    module = models.CharField(max_length=50, db_index=True)
    description = models.TextField(blank=True)

    class Meta:
        db_table = 'permissions'
        ordering = ['module', 'code']

    def __str__(self):
        return f'{self.module}: {self.code}'


class RolePermission(TimeStampedModel):
    """Mapping table between roles and permissions."""

    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='role_permissions')
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE, related_name='role_permissions')

    class Meta:
        db_table = 'role_permissions'
        unique_together = ('role', 'permission')

    def __str__(self):
        return f'{self.role.name} -> {self.permission.code}'


class UserManager(BaseUserManager):
    """Custom manager for email-based User authentication."""

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email address is required.')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        role, _ = Role.objects.get_or_create(
            name=Role.SUPER_ADMIN,
            defaults={'display_name': 'Super Admin', 'description': 'Full system access'},
        )
        extra_fields.setdefault('role', role)
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin, TimeStampedModel):
    """Custom User model using email as the unique identifier."""

    email = models.EmailField(max_length=255, unique=True, db_index=True)
    full_name = models.CharField(max_length=150)
    role = models.ForeignKey(
        Role, on_delete=models.PROTECT, related_name='users', null=True, blank=True
    )
    is_active = models.BooleanField(default=True, db_index=True)
    is_staff = models.BooleanField(default=False)
    theme_preference = models.CharField(
        max_length=10, choices=[('light', 'Light'), ('dark', 'Dark')], default='light'
    )

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['full_name']

    class Meta:
        db_table = 'users'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.full_name} ({self.email})'

    @property
    def role_name(self):
        return self.role.name if self.role else Role.EMPLOYEE


class PasswordResetToken(TimeStampedModel):
    """One-time token / 6-digit OTP for password reset flow."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reset_tokens')
    token = models.UUIDField(default=uuid.uuid4, unique=True, db_index=True)
    otp_code = models.CharField(max_length=6, blank=True, db_index=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)

    class Meta:
        db_table = 'password_reset_tokens'


class PasswordHistory(TimeStampedModel):
    """Stores previous password hashes so users cannot reuse old passwords."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='password_history')
    password_hash = models.CharField(max_length=255)

    class Meta:
        db_table = 'password_history'
        ordering = ['-created_at']


class CompanySettings(TimeStampedModel):
    """Singleton-style company & policy configuration."""

    company_name = models.CharField(max_length=150, default='PEOPLY Enterprise')
    tagline = models.CharField(max_length=200, default='People. Work. Growth.')
    logo = models.ImageField(upload_to='company/', null=True, blank=True)
    email = models.EmailField(default='hr@peoply.local')
    phone = models.CharField(max_length=30, default='+91 80 4000 1000')
    address = models.TextField(default='Bengaluru, Karnataka, India')
    working_days = models.JSONField(default=list)  # e.g. ["MON","TUE","WED","THU","FRI"]
    work_start_time = models.TimeField(default='09:30:00')
    work_end_time = models.TimeField(default='18:30:00')
    grace_period_minutes = models.PositiveIntegerField(default=15)
    half_day_hours = models.DecimalField(max_digits=4, decimal_places=2, default=4.00)
    full_day_hours = models.DecimalField(max_digits=4, decimal_places=2, default=8.00)
    overtime_threshold_hours = models.DecimalField(max_digits=4, decimal_places=2, default=9.00)
    # Configurable Indian Payroll Statutory Parameters
    pf_employee_rate = models.DecimalField(max_digits=5, decimal_places=2, default=12.00)
    pf_employer_rate = models.DecimalField(max_digits=5, decimal_places=2, default=12.00)
    esi_employee_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0.75)
    esi_employer_rate = models.DecimalField(max_digits=5, decimal_places=2, default=3.25)
    esi_salary_limit = models.DecimalField(max_digits=10, decimal_places=2, default=21000.00)
    professional_tax_amount = models.DecimalField(max_digits=8, decimal_places=2, default=200.00)
    tds_enabled = models.BooleanField(default=True)
    leave_approval_levels = models.PositiveSmallIntegerField(default=2)  # 1=Manager/HR, 2=Manager->HR

    class Meta:
        db_table = 'company_settings'

    def __str__(self):
        return self.company_name


class AuditLog(TimeStampedModel):
    """Immutable audit trail for security-sensitive and administrative actions."""

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='audit_logs')
    action = models.CharField(max_length=100, db_index=True)
    module = models.CharField(max_length=60, db_index=True)
    target_id = models.CharField(max_length=64, blank=True)
    description = models.TextField()
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        db_table = 'audit_logs'
        ordering = ['-created_at']

    def __str__(self):
        return f'[{self.module}] {self.action} by {self.user}'

