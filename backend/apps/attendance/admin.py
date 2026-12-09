from django.contrib import admin
from apps.attendance.models import Attendance, AttendanceCorrection

admin.site.register([Attendance, AttendanceCorrection])

