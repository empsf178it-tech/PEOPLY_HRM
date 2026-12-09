from datetime import datetime, timedelta
from decimal import Decimal
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.models import CompanySettings, Role
from apps.accounts.permissions import IsHRAdminOrSuperAdmin, IsManagerOrAbove, get_user_role
from apps.accounts.utils import log_audit
from apps.attendance.models import Attendance, AttendanceCorrection
from apps.attendance.serializers import AttendanceCorrectionSerializer, AttendanceSerializer


def _get_policy_for_employee(employee):
    settings_obj, _ = CompanySettings.objects.get_or_create(
        pk=1, defaults={'working_days': ['MON', 'TUE', 'WED', 'THU', 'FRI']}
    )
    shift = employee.shift
    start_time = shift.start_time if shift else settings_obj.work_start_time
    end_time = shift.end_time if shift else settings_obj.work_end_time
    grace_minutes = shift.grace_minutes if shift else settings_obj.grace_period_minutes
    return settings_obj, start_time, end_time, grace_minutes


def _recalculate_attendance(att, settings_obj, start_time, end_time):
    if not att.check_in or not att.check_out:
        return
    total_seconds = (att.check_out - att.check_in).total_seconds() - (att.break_minutes * 60)
    hours = max(Decimal('0.00'), Decimal(str(round(total_seconds / 3600.0, 2))))
    att.working_hours = hours

    ot_threshold = settings_obj.overtime_threshold_hours
    att.overtime_hours = max(Decimal('0.00'), hours - ot_threshold)

    local_out = timezone.localtime(att.check_out).time()
    att.is_early_departure = local_out < end_time

    if hours < settings_obj.half_day_hours:
        att.status = 'HALF_DAY'
    elif att.is_late:
        att.status = 'LATE'
    else:
        att.status = 'PRESENT'


class AttendanceViewSet(viewsets.ModelViewSet):
    queryset = Attendance.objects.select_related('employee__department', 'employee__shift').all()
    serializer_class = AttendanceSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ['employee__employee_id', 'employee__full_name']
    filterset_fields = ['employee', 'date', 'status', 'employee__department']

    def get_queryset(self):
        qs = super().get_queryset()
        role = get_user_role(self.request.user)
        emp = getattr(self.request.user, 'employee_profile', None)

        month = self.request.query_params.get('month')
        year = self.request.query_params.get('year')
        if month and year:
            qs = qs.filter(date__month=int(month), date__year=int(year))

        if role in (Role.SUPER_ADMIN, Role.HR_ADMIN):
            return qs
        if role == Role.MANAGER and emp:
            return qs.filter(employee__reporting_manager=emp) | qs.filter(employee=emp)
        if emp:
            return qs.filter(employee=emp)
        return qs.none()

    @action(detail=False, methods=['get'])
    def today(self, request):
        emp = getattr(request.user, 'employee_profile', None)
        if not emp:
            return Response({'attendance': None})
        att = Attendance.objects.filter(employee=emp, date=timezone.localdate()).first()
        return Response({'attendance': AttendanceSerializer(att).data if att else None})

    @action(detail=False, methods=['post'])
    def check_in(self, request):
        emp = getattr(request.user, 'employee_profile', None)
        if not emp:
            return Response({'success': False, 'message': 'Employee profile not found.'}, status=status.HTTP_400_BAD_REQUEST)
        today = timezone.localdate()
        if Attendance.objects.filter(employee=emp, date=today, check_in__isnull=False).exists():
            return Response({'success': False, 'message': 'Already checked in today.'}, status=status.HTTP_400_BAD_REQUEST)

        now = timezone.now()
        settings_obj, start_time, _, grace_minutes = _get_policy_for_employee(emp)
        grace_dt = timezone.make_aware(datetime.combine(today, start_time)) + timedelta(minutes=grace_minutes)
        is_late = now > grace_dt

        att, _ = Attendance.objects.update_or_create(
            employee=emp,
            date=today,
            defaults={
                'check_in': now,
                'is_late': is_late,
                'status': 'LATE' if is_late else 'PRESENT',
            },
        )
        log_audit(request.user, 'CHECK_IN', 'attendance', f'{emp.employee_id} checked in.', att.id, request)
        return Response(AttendanceSerializer(att).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['post'])
    def check_out(self, request):
        emp = getattr(request.user, 'employee_profile', None)
        if not emp:
            return Response({'success': False, 'message': 'Employee profile not found.'}, status=status.HTTP_400_BAD_REQUEST)
        today = timezone.localdate()
        att = Attendance.objects.filter(employee=emp, date=today).first()
        if not att or not att.check_in:
            return Response({'success': False, 'message': 'You have not checked in today.'}, status=status.HTTP_400_BAD_REQUEST)
        if att.check_out:
            return Response({'success': False, 'message': 'Already checked out today.'}, status=status.HTTP_400_BAD_REQUEST)

        now = timezone.now()
        if att.break_start:
            break_secs = (now - att.break_start).total_seconds()
            att.break_minutes += max(0, int(break_secs // 60))
            att.break_start = None

        att.check_out = now
        settings_obj, start_time, end_time, _ = _get_policy_for_employee(emp)
        _recalculate_attendance(att, settings_obj, start_time, end_time)
        att.save()
        log_audit(request.user, 'CHECK_OUT', 'attendance', f'{emp.employee_id} checked out ({att.working_hours} hrs).', att.id, request)
        return Response(AttendanceSerializer(att).data)

    @action(detail=False, methods=['post'])
    def toggle_break(self, request):
        emp = getattr(request.user, 'employee_profile', None)
        if not emp:
            return Response({'success': False, 'message': 'Employee profile not found.'}, status=status.HTTP_400_BAD_REQUEST)
        att = Attendance.objects.filter(employee=emp, date=timezone.localdate()).first()
        if not att or not att.check_in or att.check_out:
            return Response({'success': False, 'message': 'Break can only be toggled while checked in.'}, status=status.HTTP_400_BAD_REQUEST)

        now = timezone.now()
        if att.break_start:
            mins = max(1, int((now - att.break_start).total_seconds() // 60))
            att.break_minutes += mins
            att.break_start = None
            msg = f'Break ended (+{mins} min).'
        else:
            att.break_start = now
            msg = 'Break started.'
        att.save(update_fields=['break_start', 'break_minutes', 'updated_at'])
        return Response({'success': True, 'message': msg, 'attendance': AttendanceSerializer(att).data})


class AttendanceCorrectionViewSet(viewsets.ModelViewSet):
    queryset = AttendanceCorrection.objects.select_related('employee', 'reviewed_by').all()
    serializer_class = AttendanceCorrectionSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['status', 'employee']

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
        emp = getattr(self.request.user, 'employee_profile', None)
        serializer.save(employee=emp)

    @action(detail=True, methods=['post'], permission_classes=[IsManagerOrAbove])
    def review(self, request, pk=None):
        correction = self.get_object()
        if correction.status != 'PENDING':
            return Response({'success': False, 'message': 'Correction already reviewed.'}, status=status.HTTP_400_BAD_REQUEST)

        decision = request.data.get('decision', '').upper()
        if decision not in ('APPROVED', 'REJECTED'):
            return Response({'success': False, 'message': 'Decision must be APPROVED or REJECTED.'}, status=status.HTTP_400_BAD_REQUEST)

        reviewer = getattr(request.user, 'employee_profile', None)
        correction.status = decision
        correction.reviewed_by = reviewer
        correction.review_remarks = request.data.get('remarks', '')
        correction.save()

        if decision == 'APPROVED':
            emp = correction.employee
            settings_obj, start_time, end_time, grace_minutes = _get_policy_for_employee(emp)
            att, _ = Attendance.objects.get_or_create(employee=emp, date=correction.date)
            att.check_in = correction.requested_check_in
            att.check_out = correction.requested_check_out
            grace_dt = timezone.make_aware(datetime.combine(correction.date, start_time)) + timedelta(minutes=grace_minutes)
            att.is_late = att.check_in > grace_dt
            _recalculate_attendance(att, settings_obj, start_time, end_time)
            att.notes = f'Regularized: {correction.reason}'
            att.save()
            correction.attendance = att
            correction.save(update_fields=['attendance'])

        log_audit(request.user, f'CORRECTION_{decision}', 'attendance', f'{decision} correction #{correction.id}.', correction.id, request)
        return Response(AttendanceCorrectionSerializer(correction).data)

