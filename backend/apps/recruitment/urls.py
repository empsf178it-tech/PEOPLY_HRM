from django.urls import include, path
from rest_framework.routers import DefaultRouter
from apps.recruitment.views import CandidateViewSet, InterviewViewSet, JobOpeningViewSet

router = DefaultRouter()
router.register('jobs', JobOpeningViewSet, basename='job-openings')
router.register('candidates', CandidateViewSet, basename='candidates')
router.register('interviews', InterviewViewSet, basename='interviews')

urlpatterns = [
    path('', include(router.urls)),
]

