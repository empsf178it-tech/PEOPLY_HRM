from django.contrib import admin
from apps.accounts.models import AuditLog, CompanySettings, Permission, Role, RolePermission, User

admin.site.register([User, Role, Permission, RolePermission, CompanySettings, AuditLog])

