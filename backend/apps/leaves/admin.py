from django.contrib import admin
from apps.leaves.models import LeaveApproval, LeaveBalance, LeaveRequest, LeaveType

admin.site.register([LeaveType, LeaveBalance, LeaveRequest, LeaveApproval])

