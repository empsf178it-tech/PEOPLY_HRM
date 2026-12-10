from datetime import timedelta
import secrets
from django.conf import settings
from django.contrib.auth.hashers import check_password
from django.utils import timezone
from rest_framework import generics, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.mailer import build_premium_email_html, send_peoply_email

from apps.accounts.models import (
    AuditLog,
    CompanySettings,
    PasswordHistory,
    PasswordResetToken,
    Permission,
    Role,
    RolePermission,
    User,
)
from apps.accounts.permissions import IsHRAdminOrSuperAdmin, IsSuperAdmin
from apps.accounts.serializers import (
    AuditLogSerializer,
    ChangePasswordSerializer,
    CompanySettingsSerializer,
    ForgotPasswordSerializer,
    LoginSerializer,
    PermissionSerializer,
    ResetPasswordSerializer,
    RoleSerializer,
    UserCreateSerializer,
    UserSerializer,
    VerifyOTPSerializer,
)
from apps.accounts.utils import log_audit


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        user.last_login = timezone.now()
        user.save(update_fields=['last_login'])
        log_audit(user, 'LOGIN', 'accounts', f'{user.email} signed in.', request=request)
        return Response({
            'success': True,
            'access': serializer.validated_data['access'],
            'refresh': serializer.validated_data['refresh'],
            'user': UserSerializer(user, context={'request': request}).data,
        })


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get('refresh')
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except Exception:
                pass
        log_audit(request.user, 'LOGOUT', 'accounts', f'{request.user.email} signed out.', request=request)
        return Response({'success': True, 'message': 'Logged out successfully.'})


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user, context={'request': request}).data)

    def patch(self, request):
        allowed = {}
        if 'theme_preference' in request.data and request.data['theme_preference'] in ('light', 'dark'):
            allowed['theme_preference'] = request.data['theme_preference']
        if 'full_name' in request.data and str(request.data['full_name']).strip():
            allowed['full_name'] = str(request.data['full_name']).strip()
        for k, v in allowed.items():
            setattr(request.user, k, v)
        if allowed:
            request.user.save(update_fields=list(allowed.keys()) + ['updated_at'])
        return Response(UserSerializer(request.user, context={'request': request}).data)


def _update_user_password(user, new_password):
    """Prevent reusing current or any prior password, then save history and update."""
    if user.check_password(new_password):
        raise ValidationError('You cannot reuse your current or previous passwords.')
    for hist in user.password_history.all():
        if check_password(new_password, hist.password_hash):
            raise ValidationError('You cannot reuse your current or previous passwords.')
    if user.password:
        PasswordHistory.objects.create(user=user, password_hash=user.password)
    user.set_password(new_password)
    user.save(update_fields=['password', 'updated_at'])


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if not request.user.check_password(serializer.validated_data['old_password']):
            return Response(
                {'success': False, 'message': 'Current password is incorrect.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        _update_user_password(request.user, serializer.validated_data['new_password'])
        log_audit(request.user, 'PASSWORD_CHANGE', 'accounts', 'User changed password.', request=request)
        return Response({'success': True, 'message': 'Password updated successfully.'})


class ForgotPasswordView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data['email'].strip().lower()
        user = User.objects.filter(email__iexact=email, is_active=True).first()
        if not user:
            return Response(
                {'success': False, 'message': 'No active account found with that email.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        otp_code = f'{secrets.randbelow(1000000):06d}'
        PasswordResetToken.objects.create(
            user=user,
            otp_code=otp_code,
            expires_at=timezone.now() + timedelta(minutes=15),
        )
        subject = 'PEOPLY Password Reset Verification Code'
        body = (
            f'Hi {user.full_name},\n\n'
            f'Your 6-digit password reset OTP is: {otp_code}\n'
            f'This OTP expires in 15 minutes.\n\n'
            f'If you did not request this, please ignore this email.'
        )
        html_body = build_premium_email_html(
            title='Password Reset Verification',
            greeting=f'Hi {user.full_name},',
            intro='Use the 6-digit verification code below to reset your PEOPLY account password.',
            otp_code=otp_code,
            cta_label='Reset Password',
            cta_url=f'https://empsf178it-tech.github.io/PEOPLY_HRM/frontend/auth/reset-password.html?email={user.email}',
            footer_note='If you did not request a password reset, you can safely ignore this email.',
        )
        send_peoply_email(subject, body, [user.email], html_message=html_body)

        return Response({
            'success': True,
            'message': '6-digit OTP has been sent to your email.',
        })


class VerifyOTPView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = VerifyOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data['email'].strip().lower()
        otp = serializer.validated_data['otp'].strip()
        token_obj = PasswordResetToken.objects.filter(
            user__email__iexact=email,
            otp_code=otp,
            is_used=False,
            expires_at__gt=timezone.now(),
        ).first()
        if not token_obj:
            return Response(
                {'success': False, 'message': 'Invalid or expired 6-digit OTP.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response({'success': True, 'message': 'OTP verified. Please set your new password.'})


class ResetPasswordView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        qs = PasswordResetToken.objects.filter(
            is_used=False,
            expires_at__gt=timezone.now(),
        ).select_related('user')
        if serializer.validated_data.get('token'):
            token_obj = qs.filter(token=serializer.validated_data['token']).first()
        else:
            email = serializer.validated_data['email'].strip().lower()
            otp = serializer.validated_data['otp'].strip()
            token_obj = qs.filter(user__email__iexact=email, otp_code=otp).order_by('-created_at').first()

        if not token_obj:
            return Response(
                {'success': False, 'message': 'Invalid or expired OTP / reset token.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = token_obj.user
        _update_user_password(user, serializer.validated_data['new_password'])
        token_obj.is_used = True
        token_obj.save(update_fields=['is_used', 'updated_at'])
        log_audit(user, 'PASSWORD_RESET', 'accounts', 'Password reset via OTP.', request=request)
        return Response({'success': True, 'message': 'Password has been reset successfully.'})


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.select_related('role', 'employee_profile__department').all()
    permission_classes = [IsSuperAdmin]
    search_fields = ['email', 'full_name']
    filterset_fields = ['role', 'is_active']

    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer
        return UserSerializer

    @action(detail=True, methods=['post'])
    def toggle_active(self, request, pk=None):
        user = self.get_object()
        if user == request.user:
            return Response(
                {'success': False, 'message': 'You cannot deactivate your own account.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.is_active = not user.is_active
        user.save(update_fields=['is_active', 'updated_at'])
        state = 'activated' if user.is_active else 'deactivated'
        log_audit(request.user, 'USER_TOGGLE', 'accounts', f'User {user.email} {state}.', user.id, request)
        return Response({'success': True, 'is_active': user.is_active, 'message': f'User {state}.'})


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.prefetch_related('role_permissions__permission').all()
    serializer_class = RoleSerializer
    permission_classes = [IsSuperAdmin]
    pagination_class = None

    @action(detail=True, methods=['post'])
    def assign_permissions(self, request, pk=None):
        role = self.get_object()
        codes = request.data.get('permission_codes', [])
        perms = Permission.objects.filter(code__in=codes)
        RolePermission.objects.filter(role=role).delete()
        RolePermission.objects.bulk_create([RolePermission(role=role, permission=p) for p in perms])
        log_audit(request.user, 'ROLE_PERMISSIONS', 'accounts', f'Updated permissions for {role.name}.', role.id, request)
        return Response(RoleSerializer(role).data)


class PermissionListView(generics.ListAPIView):
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [IsSuperAdmin]
    pagination_class = None


class CompanySettingsView(APIView):
    def get_permissions(self):
        if self.request.method == 'GET':
            return [IsAuthenticated()]
        return [IsSuperAdmin()]

    def get(self, request):
        obj, _ = CompanySettings.objects.get_or_create(
            pk=1, defaults={'working_days': ['MON', 'TUE', 'WED', 'THU', 'FRI']}
        )
        return Response(CompanySettingsSerializer(obj, context={'request': request}).data)

    def patch(self, request):
        obj, _ = CompanySettings.objects.get_or_create(
            pk=1, defaults={'working_days': ['MON', 'TUE', 'WED', 'THU', 'FRI']}
        )
        serializer = CompanySettingsSerializer(obj, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        log_audit(request.user, 'SETTINGS_UPDATE', 'accounts', 'Updated company settings.', obj.id, request)
        return Response(serializer.data)


class AuditLogListView(generics.ListAPIView):
    queryset = AuditLog.objects.select_related('user').all()
    serializer_class = AuditLogSerializer
    permission_classes = [IsHRAdminOrSuperAdmin]
    search_fields = ['action', 'module', 'description', 'user__email']
    filterset_fields = ['module', 'action']

