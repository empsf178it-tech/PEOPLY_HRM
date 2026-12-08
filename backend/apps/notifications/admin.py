from django.contrib import admin
from apps.notifications.models import Announcement, Notification

admin.site.register([Notification, Announcement])

