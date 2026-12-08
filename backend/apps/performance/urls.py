from django.urls import include, path
from rest_framework.routers import DefaultRouter
from apps.performance.views import EmployeeGoalViewSet, PerformanceReviewViewSet

router = DefaultRouter()
router.register('goals', EmployeeGoalViewSet, basename='employee-goals')
router.register('reviews', PerformanceReviewViewSet, basename='performance-reviews')

urlpatterns = [
    path('', include(router.urls)),
]

