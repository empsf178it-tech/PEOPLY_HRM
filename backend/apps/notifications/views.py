from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from apps.accounts.models import User
from apps.accounts.permissions import IsAdminOrReadOnly
from apps.notifications.models import Announcement, Notification
from apps.notifications.serializers import AnnouncementSerializer, NotificationSerializer


class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['category', 'is_read']

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)

    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        notif = self.get_object()
        notif.is_read = True
        notif.save(update_fields=['is_read', 'updated_at'])
        return Response(NotificationSerializer(notif).data)

    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        count = self.get_queryset().filter(is_read=False).update(is_read=True)
        return Response({'success': True, 'marked_count': count})

    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        return Response({'unread_count': self.get_queryset().filter(is_read=False).count()})


class AnnouncementViewSet(viewsets.ModelViewSet):
    queryset = Announcement.objects.select_related('department', 'created_by').filter(is_active=True)
    serializer_class = AnnouncementSerializer
    permission_classes = [IsAdminOrReadOnly]
    search_fields = ['title', 'content']
    filterset_fields = ['priority', 'department']

    def perform_create(self, serializer):
        ann = serializer.save(created_by=self.request.user)
        users = User.objects.filter(is_active=True)
        if ann.department:
            users = users.filter(employee_profile__department=ann.department)
        Notification.objects.bulk_create([
            Notification(
                user=u,
                title=f'Announcement: {ann.title}',
                message=ann.content[:180],
                category='ANNOUNCEMENT',
            )
            for u in users
        ])

    def perform_destroy(self, instance):
        instance.soft_delete()

