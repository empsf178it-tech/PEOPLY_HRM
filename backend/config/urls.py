from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


def api_root(request):
    return JsonResponse({
        'application': 'PEOPLY HRMS API',
        'status': 'running',
        'frontend_url': 'http://127.0.0.1:5500/auth/login.html',
        'endpoints': [
            '/api/v1/auth/',
            '/api/v1/departments/',
            '/api/v1/employees/',
            '/api/v1/attendance/',
            '/api/v1/leaves/',
            '/api/v1/payroll/',
            '/api/v1/recruitment/',
            '/api/v1/performance/',
            '/api/v1/documents/',
            '/api/v1/notifications/',
            '/api/v1/reports/',
        ],
    })


urlpatterns = [
    path('', api_root, name='root'),
    path('api/v1/', api_root, name='api-root'),
    path('admin/', admin.site.urls),
    path('api/v1/auth/', include('apps.accounts.urls')),
    path('api/v1/departments/', include('apps.departments.urls')),
    path('api/v1/employees/', include('apps.employees.urls')),
    path('api/v1/attendance/', include('apps.attendance.urls')),
    path('api/v1/leaves/', include('apps.leaves.urls')),
    path('api/v1/payroll/', include('apps.payroll.urls')),
    path('api/v1/recruitment/', include('apps.recruitment.urls')),
    path('api/v1/performance/', include('apps.performance.urls')),
    path('api/v1/documents/', include('apps.documents.urls')),
    path('api/v1/notifications/', include('apps.notifications.urls')),
    path('api/v1/reports/', include('apps.reports.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

