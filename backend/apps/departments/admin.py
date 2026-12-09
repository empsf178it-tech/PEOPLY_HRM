from django.contrib import admin
from apps.departments.models import Department, Designation, Holiday, Shift

admin.site.register([Department, Designation, Shift, Holiday])

