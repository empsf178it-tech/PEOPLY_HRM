from django.urls import include, path
from rest_framework.routers import DefaultRouter
from apps.attendance.views import AttendanceCorrectionViewSet, AttendanceViewSet

router = DefaultRouter()
router.register('logs', AttendanceViewSet, basename='attendance-logs')
router.register('corrections', AttendanceCorrectionViewSet, basename='attendance-corrections')

urlpatterns = [
    path('', include(router.urls)),
]

