from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from apps.accounts.views import (
    AuditLogListView,
    ChangePasswordView,
    CompanySettingsView,
    ForgotPasswordView,
    LoginView,
    LogoutView,
    MeView,
    PermissionListView,
    ResetPasswordView,
    RoleViewSet,
    UserViewSet,
    VerifyOTPView,
)

router = DefaultRouter()
router.register('users', UserViewSet, basename='users')
router.register('roles', RoleViewSet, basename='roles')

urlpatterns = [
    path('login/', LoginView.as_view(), name='auth-login'),
    path('logout/', LogoutView.as_view(), name='auth-logout'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    path('me/', MeView.as_view(), name='auth-me'),
    path('change-password/', ChangePasswordView.as_view(), name='auth-change-password'),
    path('forgot-password/', ForgotPasswordView.as_view(), name='auth-forgot-password'),
    path('verify-otp/', VerifyOTPView.as_view(), name='auth-verify-otp'),
    path('reset-password/', ResetPasswordView.as_view(), name='auth-reset-password'),
    path('permissions/', PermissionListView.as_view(), name='permissions-list'),
    path('settings/', CompanySettingsView.as_view(), name='company-settings'),
    path('audit-logs/', AuditLogListView.as_view(), name='audit-logs'),
    path('', include(router.urls)),
]

