from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.accounts.permissions import IsAdminOrReadOnly, IsHRAdminOrSuperAdmin
from apps.accounts.utils import log_audit
from apps.departments.models import Department, Designation, Holiday, Shift
from apps.departments.serializers import (
    DepartmentSerializer,
    DesignationSerializer,
    HolidaySerializer,
    ShiftSerializer,
)


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.select_related('head').all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsAdminOrReadOnly]
    search_fields = ['name', 'code']
    filterset_fields = ['is_active']
    pagination_class = None

    def perform_create(self, serializer):
        obj = serializer.save()
        log_audit(self.request.user, 'CREATE', 'departments', f'Created department {obj.name}', obj.id, self.request)

    def perform_update(self, serializer):
        obj = serializer.save()
        log_audit(self.request.user, 'UPDATE', 'departments', f'Updated department {obj.name}', obj.id, self.request)

    def perform_destroy(self, instance):
        instance.soft_delete()
        log_audit(self.request.user, 'DELETE', 'departments', f'Deleted department {instance.name}', instance.id, self.request)


class DesignationViewSet(viewsets.ModelViewSet):
    queryset = Designation.objects.select_related('department').all()
    serializer_class = DesignationSerializer
    permission_classes = [IsAdminOrReadOnly]
    search_fields = ['title', 'department__name']
    filterset_fields = ['department']
    pagination_class = None

    def perform_destroy(self, instance):
        instance.soft_delete()


class ShiftViewSet(viewsets.ModelViewSet):
    queryset = Shift.objects.select_related('department').all()
    serializer_class = ShiftSerializer
    permission_classes = [IsAdminOrReadOnly]
    search_fields = ['name']
    filterset_fields = ['department', 'is_default']
    pagination_class = None

    @action(detail=True, methods=['post'], permission_classes=[IsHRAdminOrSuperAdmin])
    def assign_employees(self, request, pk=None):
        shift = self.get_object()
        emp_ids = request.data.get('employee_ids', [])
        from apps.employees.models import Employee
        updated = Employee.objects.filter(id__in=emp_ids).update(shift=shift)
        log_audit(request.user, 'SHIFT_ASSIGN', 'departments', f'Assigned shift {shift.name} to {updated} employees.', shift.id, request)
        return Response({'success': True, 'updated_count': updated})

    def perform_destroy(self, instance):
        instance.soft_delete()


class HolidayViewSet(viewsets.ModelViewSet):
    queryset = Holiday.objects.all()
    serializer_class = HolidaySerializer
    permission_classes = [IsAdminOrReadOnly]
    search_fields = ['name']
    filterset_fields = ['holiday_type', 'is_optional']
    pagination_class = None

    def perform_destroy(self, instance):
        instance.soft_delete()

