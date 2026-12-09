from django.urls import include, path
from rest_framework.routers import DefaultRouter
from apps.notifications.views import AnnouncementViewSet, NotificationViewSet

router = DefaultRouter()
router.register('items', NotificationViewSet, basename='notifications')
router.register('announcements', AnnouncementViewSet, basename='announcements')

urlpatterns = [
    path('', include(router.urls)),
]

