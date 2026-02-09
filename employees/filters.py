import django_filters
from .models import Employee


class EmployeeFilter(django_filters.FilterSet):
    skills = django_filters.CharFilter(
        field_name='skills__name',
        lookup_expr='icontains'
    )

    class Meta:
        model = Employee
        fields = [
            'skills',
            'work_experience',
        ]