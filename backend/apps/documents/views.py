import os
from django.http import FileResponse
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.models import Role
from apps.accounts.permissions import IsHRAdminOrSuperAdmin, get_user_role
from apps.accounts.utils import log_audit
from apps.documents.models import EmployeeDocument
from apps.documents.serializers import EmployeeDocumentSerializer


class EmployeeDocumentViewSet(viewsets.ModelViewSet):
    queryset = EmployeeDocument.objects.select_related('employee', 'uploaded_by').all()
    serializer_class = EmployeeDocumentSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    search_fields = ['title', 'employee__employee_id', 'employee__full_name']
    filterset_fields = ['category', 'employee']

    def get_permissions(self):
        if self.action in ('list', 'retrieve', 'download'):
            return [IsAuthenticated()]
        return [IsHRAdminOrSuperAdmin()]

    def get_queryset(self):
        qs = super().get_queryset()
        role = get_user_role(self.request.user)
        if role in (Role.SUPER_ADMIN, Role.HR_ADMIN):
            return qs
        emp = getattr(self.request.user, 'employee_profile', None)
        if emp:
            return qs.filter(employee=emp)
        return qs.none()

    def perform_create(self, serializer):
        doc = serializer.save(uploaded_by=self.request.user)
        log_audit(self.request.user, 'DOCUMENT_UPLOAD', 'documents', f'Uploaded {doc.title} for {doc.employee.employee_id}.', doc.id, self.request)

    def perform_destroy(self, instance):
        instance.soft_delete()

    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        doc = self.get_object()
        if not doc.file or not os.path.exists(doc.file.path):
            return Response({'success': False, 'message': 'File not found.'}, status=status.HTTP_404_NOT_FOUND)
        return FileResponse(open(doc.file.path, 'rb'), as_attachment=True, filename=os.path.basename(doc.file.name))

