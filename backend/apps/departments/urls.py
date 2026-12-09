from django.urls import include, path
from rest_framework.routers import DefaultRouter
from apps.departments.views import (
    DepartmentViewSet,
    DesignationViewSet,
    HolidayViewSet,
    ShiftViewSet,
)

router = DefaultRouter()
router.register('list', DepartmentViewSet, basename='departments')
router.register('designations', DesignationViewSet, basename='designations')
router.register('shifts', ShiftViewSet, basename='shifts')
router.register('holidays', HolidayViewSet, basename='holidays')

urlpatterns = [
    path('', include(router.urls)),
]

