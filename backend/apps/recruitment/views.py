from django.db import transaction
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from apps.accounts.models import Role, User
from apps.accounts.permissions import IsHRAdminOrSuperAdmin, IsManagerOrAbove
from apps.accounts.utils import log_audit
from apps.employees.models import Employee
from apps.recruitment.models import Candidate, Interview, JobOpening
from apps.recruitment.serializers import (
    CandidateSerializer,
    InterviewSerializer,
    JobOpeningSerializer,
)


class JobOpeningViewSet(viewsets.ModelViewSet):
    queryset = JobOpening.objects.select_related('department', 'designation').all()
    serializer_class = JobOpeningSerializer
    permission_classes = [IsHRAdminOrSuperAdmin]
    search_fields = ['title', 'department__name', 'location']
    filterset_fields = ['status', 'department']

    def perform_destroy(self, instance):
        instance.soft_delete()


class CandidateViewSet(viewsets.ModelViewSet):
    queryset = Candidate.objects.select_related('job_opening__department', 'converted_employee').prefetch_related('interviews').all()
    serializer_class = CandidateSerializer
    permission_classes = [IsHRAdminOrSuperAdmin]
    parser_classes = [JSONParser, MultiPartParser, FormParser]
    search_fields = ['full_name', 'email', 'job_opening__title']
    filterset_fields = ['stage', 'job_opening']

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def convert_to_employee(self, request, pk=None):
        candidate = self.get_object()
        if candidate.converted_employee:
            return Response({'success': False, 'message': 'Candidate already converted to employee.'}, status=status.HTTP_400_BAD_REQUEST)
        if Employee.objects.filter(email=candidate.email.lower()).exists():
            return Response({'success': False, 'message': 'An employee with this email already exists.'}, status=status.HTTP_400_BAD_REQUEST)

        emp_role, _ = Role.objects.get_or_create(name=Role.EMPLOYEE, defaults={'display_name': 'Employee'})
        user, created = User.objects.get_or_create(
            email=candidate.email.lower(),
            defaults={'full_name': candidate.full_name, 'role': emp_role, 'is_active': True},
        )
        if created:
            user.set_password('Peoply@123')
            user.save()

        joining_date = request.data.get('joining_date') or timezone.localdate()
        employee = Employee.objects.create(
            user=user,
            full_name=candidate.full_name,
            email=candidate.email.lower(),
            phone=candidate.phone,
            department=candidate.job_opening.department,
            designation=candidate.job_opening.designation,
            joining_date=joining_date,
            employment_type=candidate.job_opening.employment_type,
            employment_status='ACTIVE',
        )
        candidate.stage = 'CONVERTED'
        candidate.converted_employee = employee
        candidate.save(update_fields=['stage', 'converted_employee', 'updated_at'])
        log_audit(request.user, 'CANDIDATE_CONVERT', 'recruitment', f'Converted {candidate.full_name} to {employee.employee_id}.', employee.id, request)
        return Response({
            'success': True,
            'employee_id': employee.id,
            'employee_code': employee.employee_id,
            'candidate': CandidateSerializer(candidate).data,
        })

    def perform_destroy(self, instance):
        instance.soft_delete()


class InterviewViewSet(viewsets.ModelViewSet):
    queryset = Interview.objects.select_related('candidate__job_opening', 'interviewer').all()
    serializer_class = InterviewSerializer
    permission_classes = [IsManagerOrAbove]
    filterset_fields = ['status', 'candidate', 'interviewer']

