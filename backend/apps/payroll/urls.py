from django.urls import include, path
from rest_framework.routers import DefaultRouter
from apps.payroll.views import (
    PayrollRecordViewSet,
    PayslipViewSet,
    SalaryComponentViewSet,
    SalaryStructureViewSet,
)

router = DefaultRouter()
router.register('structures', SalaryStructureViewSet, basename='salary-structures')
router.register('components', SalaryComponentViewSet, basename='salary-components')
router.register('records', PayrollRecordViewSet, basename='payroll-records')
router.register('payslips', PayslipViewSet, basename='payslips')

urlpatterns = [
    path('', include(router.urls)),
]

