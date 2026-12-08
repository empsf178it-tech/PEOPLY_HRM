from django.urls import path
from apps.reports.views import DashboardStatsView, ReportDataView, ReportExportView

urlpatterns = [
    path('dashboard/', DashboardStatsView.as_view(), name='dashboard-stats'),
    path('summary/', ReportDataView.as_view(), name='report-summary'),
    path('export/', ReportExportView.as_view(), name='report-export'),
]

