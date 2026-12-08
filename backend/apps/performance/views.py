from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from apps.accounts.models import Role
from apps.accounts.permissions import IsManagerOrAbove, get_user_role
from apps.performance.models import EmployeeGoal, PerformanceReview
from apps.performance.serializers import EmployeeGoalSerializer, PerformanceReviewSerializer


class EmployeeGoalViewSet(viewsets.ModelViewSet):
    queryset = EmployeeGoal.objects.select_related('employee').all()
    serializer_class = EmployeeGoalSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['employee', 'status']
    search_fields = ['title', 'employee__full_name']

    def get_queryset(self):
        qs = super().get_queryset()
        role = get_user_role(self.request.user)
        emp = getattr(self.request.user, 'employee_profile', None)
        if role in (Role.SUPER_ADMIN, Role.HR_ADMIN):
            return qs
        if role == Role.MANAGER and emp:
            return qs.filter(employee__reporting_manager=emp) | qs.filter(employee=emp)
        if emp:
            return qs.filter(employee=emp)
        return qs.none()


class PerformanceReviewViewSet(viewsets.ModelViewSet):
    queryset = PerformanceReview.objects.select_related('employee__department', 'reviewer').all()
    serializer_class = PerformanceReviewSerializer
    filterset_fields = ['employee', 'review_period', 'status']
    search_fields = ['employee__full_name', 'review_period']

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [IsAuthenticated()]
        return [IsManagerOrAbove()]

    def get_queryset(self):
        qs = super().get_queryset()
        role = get_user_role(self.request.user)
        emp = getattr(self.request.user, 'employee_profile', None)
        if role in (Role.SUPER_ADMIN, Role.HR_ADMIN):
            return qs
        if role == Role.MANAGER and emp:
            return qs.filter(employee__reporting_manager=emp) | qs.filter(employee=emp)
        if emp:
            return qs.filter(employee=emp)
        return qs.none()

    def perform_create(self, serializer):
        reviewer = getattr(self.request.user, 'employee_profile', None)
        serializer.save(reviewer=reviewer)

