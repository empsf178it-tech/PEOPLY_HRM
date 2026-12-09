from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.models import Role
from apps.accounts.permissions import IsHRAdminOrSuperAdmin, get_user_role
from apps.accounts.utils import log_audit
from apps.employees.emails import send_employee_offboarding_email, send_employee_welcome_email
from apps.employees.models import Employee
from apps.employees.serializers import EmployeeDetailSerializer, EmployeeDirectorySerializer


class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.select_related(
        'user', 'department', 'designation', 'reporting_manager', 'shift'
    ).all()
    parser_classes = [JSONParser, MultiPartParser, FormParser]
    search_fields = ['employee_id', 'full_name', 'email', 'phone', 'department__name']
    filterset_fields = ['department', 'designation', 'employment_status', 'employment_type', 'reporting_manager']
    ordering_fields = ['employee_id', 'full_name', 'joining_date']

    def get_permissions(self):
        if self.action in ('create', 'destroy', 'offboard', 'onboard'):
            return [IsHRAdminOrSuperAdmin()]
        return [IsAuthenticated()]

    def get_serializer_class(self):
        if self.action == 'list':
            role = get_user_role(self.request.user)
            if role in (Role.SUPER_ADMIN, Role.HR_ADMIN):
                return EmployeeDetailSerializer
            return EmployeeDirectorySerializer
        return EmployeeDetailSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        role = get_user_role(user)
        if self.request.query_params.get('my_team') == 'true' and role == Role.MANAGER:
            emp = getattr(user, 'employee_profile', None)
            if emp:
                return qs.filter(reporting_manager=emp)
            return qs.none()
        return qs

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        role = get_user_role(request.user)
        is_self = instance.user_id == request.user.id
        if role not in (Role.SUPER_ADMIN, Role.HR_ADMIN) and not is_self:
            return Response(
                {'success': False, 'message': 'You do not have permission to edit this employee.'},
                status=status.HTTP_403_FORBIDDEN,
            )
        if is_self and role not in (Role.SUPER_ADMIN, Role.HR_ADMIN):
            # Employees can only update personal contact/emergency/photo fields
            allowed = {
                'phone', 'address', 'emergency_contact_name',
                'emergency_contact_relation', 'emergency_contact_phone', 'profile_photo',
            }
            filtered_data = {k: v for k, v in request.data.items() if k in allowed}
            serializer = self.get_serializer(instance, data=filtered_data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)
        return super().update(request, *args, **kwargs)

    def perform_create(self, serializer):
        initial_password = self.request.data.get('initial_password', 'Peoply@123')
        emp = serializer.save()
        log_audit(self.request.user, 'CREATE', 'employees', f'Added employee {emp.employee_id} ({emp.full_name}).', emp.id, self.request)
        send_employee_welcome_email(emp, initial_password=initial_password)

    def perform_destroy(self, instance):
        instance.soft_delete()
        if instance.user:
            instance.user.is_active = False
            instance.user.save(update_fields=['is_active', 'updated_at'])
        log_audit(self.request.user, 'DELETE', 'employees', f'Soft-deleted employee {instance.employee_id}.', instance.id, self.request)

    @action(detail=True, methods=['post'])
    def offboard(self, request, pk=None):
        emp = self.get_object()
        emp.employment_status = 'OFFBOARDED'
        emp.offboarding_date = request.data.get('offboarding_date') or timezone.localdate()
        emp.offboarding_reason = request.data.get('offboarding_reason', '')
        emp.save(update_fields=['employment_status', 'offboarding_date', 'offboarding_reason', 'updated_at'])
        if emp.user:
            emp.user.is_active = False
            emp.user.save(update_fields=['is_active', 'updated_at'])
        log_audit(request.user, 'OFFBOARD', 'employees', f'Offboarded {emp.employee_id}.', emp.id, request)
        send_employee_offboarding_email(emp)
        return Response(EmployeeDetailSerializer(emp, context={'request': request}).data)

    @action(detail=True, methods=['post'])
    def onboard(self, request, pk=None):
        emp = self.get_object()
        emp.employment_status = 'ACTIVE'
        emp.save(update_fields=['employment_status', 'updated_at'])
        if emp.user:
            emp.user.is_active = True
            emp.user.save(update_fields=['is_active', 'updated_at'])
        log_audit(request.user, 'ONBOARD', 'employees', f'Activated/Onboarded {emp.employee_id}.', emp.id, request)
        return Response(EmployeeDetailSerializer(emp, context={'request': request}).data)

