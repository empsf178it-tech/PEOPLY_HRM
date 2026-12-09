from django.contrib import admin
from apps.employees.models import Employee, ReportingRelationship

admin.site.register([Employee, ReportingRelationship])

