from django.urls import path
from .views import EmployeeList, EmployeeDetail

urlpatterns = [
    path('employees/', EmployeeList.as_view(), name='employee_list'),
    path('employees/<int:pk>/', EmployeeDetail.as_view(), name='employee-detai'),
]
