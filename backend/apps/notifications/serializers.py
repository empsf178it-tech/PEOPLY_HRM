from rest_framework import serializers
from apps.notifications.models import Announcement, Notification


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'title', 'message', 'category', 'is_read', 'link', 'created_at']


class AnnouncementSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source='department.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.full_name', read_only=True)

    class Meta:
        model = Announcement
        fields = [
            'id', 'title', 'content', 'priority', 'department', 'department_name',
            'created_by', 'created_by_name', 'is_active', 'created_at',
        ]
        read_only_fields = ['created_by']

