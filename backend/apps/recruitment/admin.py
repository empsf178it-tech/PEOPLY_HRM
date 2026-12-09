from django.contrib import admin
from apps.recruitment.models import Candidate, Interview, JobOpening

admin.site.register([JobOpening, Candidate, Interview])

