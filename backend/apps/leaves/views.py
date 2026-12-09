from decimal import Decimal
from django.db import transaction
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.models import CompanySettings, Role
from apps.accounts.permissions import IsAdminOrReadOnly, IsManagerOrAbove, get_user_role
from apps.accounts.utils import log_audit
from apps.leaves.emails import send_leave_applied_email, send_leave_status_email
from apps.leaves.models import LeaveApproval, LeaveBalance, LeaveRequest, LeaveType
from apps.leaves.serializers import (
    LeaveBalanceSerializer,
    LeaveRequestSerializer,
    LeaveTypeSerializer,
)
from apps.notifications.models import Notification


class LeaveTypeViewSet(viewsets.ModelViewSet):
    queryset = LeaveType.objects.all()
    serializer_class = LeaveTypeSerializer
    permission_classes = [IsAdminOrReadOnly]
    pagination_class = None

    def perform_destroy(self, instance):
        instance.soft_delete()


class LeaveBalanceViewSet(viewsets.ModelViewSet):
    queryset = LeaveBalance.objects.select_related('employee', 'leave_type').all()
    serializer_class = LeaveBalanceSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['employee', 'year', 'leave_type']
    pagination_class = None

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


class LeaveRequestViewSet(viewsets.ModelViewSet):
    queryset = LeaveRequest.objects.select_related(
        'employee__department', 'employee__reporting_manager', 'leave_type'
    ).prefetch_related('approvals__approver').all()
    serializer_class = LeaveRequestSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ['employee__employee_id', 'employee__full_name', 'reason']
    filterset_fields = ['status', 'leave_type', 'employee', 'employee__department']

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

    def create(self, request, *args, **kwargs):
        emp = getattr(request.user, 'employee_profile', None)
        if not emp:
            return Response({'success': False, 'message': 'Employee profile not found.'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        start_date = serializer.validated_data['start_date']
        end_date = serializer.validated_data['end_date']
        is_half_day = serializer.validated_data.get('is_half_day', False)
        leave_type = serializer.validated_data['leave_type']

        if end_date < start_date:
            return Response({'success': False, 'message': 'End date cannot be before start date.'}, status=status.HTTP_400_BAD_REQUEST)

        total_days = Decimal('0.5') if is_half_day else Decimal(str((end_date - start_date).days + 1))

        # Check overlap with active requests
        overlap = LeaveRequest.objects.filter(
            employee=emp,
            status__in=['PENDING_MANAGER', 'PENDING_HR', 'APPROVED'],
            start_date__lte=end_date,
            end_date__gte=start_date,
        ).exists()
        if overlap:
            return Response({'success': False, 'message': 'You already have a leave request overlapping these dates.'}, status=status.HTTP_400_BAD_REQUEST)

        # Check balance for paid leave types
        if leave_type.is_paid:
            balance, _ = LeaveBalance.objects.get_or_create(
                employee=emp,
                leave_type=leave_type,
                year=start_date.year,
                defaults={'allocated_days': leave_type.days_per_year, 'used_days': Decimal('0.0')},
            )
            if Decimal(str(balance.remaining_days)) < total_days:
                return Response(
                    {'success': False, 'message': f'Insufficient {leave_type.name} balance ({balance.remaining_days} days left).'},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        initial_status = 'PENDING_MANAGER' if emp.reporting_manager else 'PENDING_HR'
        leave_req = serializer.save(employee=emp, total_days=total_days, status=initial_status)

        if emp.reporting_manager and emp.reporting_manager.user:
            Notification.objects.create(
                user=emp.reporting_manager.user,
                title='New Leave Request',
                message=f'{emp.full_name} applied for {total_days} day(s) of {leave_type.name}.',
                category='LEAVE',
            )
        log_audit(request.user, 'LEAVE_APPLY', 'leaves', f'{emp.employee_id} applied for {total_days}d {leave_type.code}.', leave_req.id, request)
        send_leave_applied_email(leave_req)
        return Response(LeaveRequestSerializer(leave_req).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'], permission_classes=[IsManagerOrAbove])
    @transaction.atomic
    def approve(self, request, pk=None):
        leave_req = self.get_object()
        role = get_user_role(request.user)
        approver = getattr(request.user, 'employee_profile', None)
        remarks = request.data.get('remarks', '')

        if leave_req.status in ('APPROVED', 'REJECTED', 'CANCELLED'):
            return Response({'success': False, 'message': f'Cannot approve a {leave_req.status} request.'}, status=status.HTTP_400_BAD_REQUEST)

        settings_obj, _ = CompanySettings.objects.get_or_create(
            pk=1, defaults={'working_days': ['MON', 'TUE', 'WED', 'THU', 'FRI']}
        )

        if leave_req.status == 'PENDING_MANAGER':
            if role == Role.MANAGER and leave_req.employee.reporting_manager != approver:
                return Response({'success': False, 'message': 'You can only approve your own team members.'}, status=status.HTTP_403_FORBIDDEN)
            LeaveApproval.objects.create(
                leave_request=leave_req, approver=approver, stage='MANAGER', decision='APPROVED', remarks=remarks
            )
            if settings_obj.leave_approval_levels >= 2 and role == Role.MANAGER:
                leave_req.status = 'PENDING_HR'
                leave_req.save(update_fields=['status', 'updated_at'])
                log_audit(request.user, 'LEAVE_MANAGER_APPROVE', 'leaves', f'Manager approved leave #{leave_req.id}; forwarded to HR.', leave_req.id, request)
                send_leave_status_email(leave_req, 'Manager Approved (Forwarded to HR)', remarks=remarks)
                return Response(LeaveRequestSerializer(leave_req).data)

        if role not in (Role.SUPER_ADMIN, Role.HR_ADMIN) and settings_obj.leave_approval_levels >= 2 and leave_req.status == 'PENDING_HR':
            return Response({'success': False, 'message': 'Final approval requires HR Admin or Super Admin.'}, status=status.HTTP_403_FORBIDDEN)

        if leave_req.status == 'PENDING_HR' or role in (Role.SUPER_ADMIN, Role.HR_ADMIN) or settings_obj.leave_approval_levels == 1:
            if leave_req.status == 'PENDING_HR':
                LeaveApproval.objects.create(
                    leave_request=leave_req, approver=approver, stage='HR', decision='APPROVED', remarks=remarks
                )
            leave_req.status = 'APPROVED'
            leave_req.save(update_fields=['status', 'updated_at'])

            if leave_req.leave_type.is_paid:
                balance, _ = LeaveBalance.objects.get_or_create(
                    employee=leave_req.employee,
                    leave_type=leave_req.leave_type,
                    year=leave_req.start_date.year,
                    defaults={'allocated_days': leave_req.leave_type.days_per_year, 'used_days': Decimal('0.0')},
                )
                balance.used_days = Decimal(str(balance.used_days)) + leave_req.total_days
                balance.save(update_fields=['used_days', 'updated_at'])

            if leave_req.employee.user:
                Notification.objects.create(
                    user=leave_req.employee.user,
                    title='Leave Approved',
                    message=f'Your {leave_req.leave_type.name} ({leave_req.start_date} to {leave_req.end_date}) has been approved.',
                    category='LEAVE',
                )
            log_audit(request.user, 'LEAVE_FINAL_APPROVE', 'leaves', f'Final approved leave #{leave_req.id}.', leave_req.id, request)
            send_leave_status_email(leave_req, 'Approved', remarks=remarks)
        return Response(LeaveRequestSerializer(leave_req).data)

    @action(detail=True, methods=['post'], permission_classes=[IsManagerOrAbove])
    def reject(self, request, pk=None):
        leave_req = self.get_object()
        if leave_req.status in ('APPROVED', 'REJECTED', 'CANCELLED'):
            return Response({'success': False, 'message': f'Cannot reject a {leave_req.status} request.'}, status=status.HTTP_400_BAD_REQUEST)

        role = get_user_role(request.user)
        approver = getattr(request.user, 'employee_profile', None)
        stage = 'HR' if role in (Role.SUPER_ADMIN, Role.HR_ADMIN) else 'MANAGER'
        LeaveApproval.objects.create(
            leave_request=leave_req,
            approver=approver,
            stage=stage,
            decision='REJECTED',
            remarks=request.data.get('remarks', ''),
        )
        leave_req.status = 'REJECTED'
        leave_req.save(update_fields=['status', 'updated_at'])
        if leave_req.employee.user:
            Notification.objects.create(
                user=leave_req.employee.user,
                title='Leave Rejected',
                message=f'Your {leave_req.leave_type.name} ({leave_req.start_date}) was rejected.',
                category='LEAVE',
            )
        log_audit(request.user, 'LEAVE_REJECT', 'leaves', f'Rejected leave #{leave_req.id}.', leave_req.id, request)
        send_leave_status_email(leave_req, 'Rejected', remarks=request.data.get('remarks', ''))
        return Response(LeaveRequestSerializer(leave_req).data)

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def cancel(self, request, pk=None):
        leave_req = self.get_object()
        emp = getattr(request.user, 'employee_profile', None)
        role = get_user_role(request.user)
        if leave_req.employee != emp and role not in (Role.SUPER_ADMIN, Role.HR_ADMIN):
            return Response({'success': False, 'message': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
        if leave_req.status in ('REJECTED', 'CANCELLED'):
            return Response({'success': False, 'message': 'Leave is already closed.'}, status=status.HTTP_400_BAD_REQUEST)

        if leave_req.status == 'APPROVED' and leave_req.leave_type.is_paid:
            balance = LeaveBalance.objects.filter(
                employee=leave_req.employee,
                leave_type=leave_req.leave_type,
                year=leave_req.start_date.year,
            ).first()
            if balance:
                balance.used_days = max(Decimal('0.0'), Decimal(str(balance.used_days)) - leave_req.total_days)
                balance.save(update_fields=['used_days', 'updated_at'])

        leave_req.status = 'CANCELLED'
        leave_req.save(update_fields=['status', 'updated_at'])
        log_audit(request.user, 'LEAVE_CANCEL', 'leaves', f'Cancelled leave #{leave_req.id}.', leave_req.id, request)
        return Response(LeaveRequestSerializer(leave_req).data)

