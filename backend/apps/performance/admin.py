from django.contrib import admin
from apps.performance.models import EmployeeGoal, PerformanceReview

admin.site.register([EmployeeGoal, PerformanceReview])

