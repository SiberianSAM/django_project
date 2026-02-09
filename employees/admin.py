from django.contrib import admin
from django import forms
from .models import Employee, Skill, EmployeeSkill, EmployeeGallery
from django.core.exceptions import ValidationError
from .validators import validate_no_dev_tester, validate_workplace_availability


class EmployeeAdminForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = '__all__'

    def clean(self):
        cleaned_data = super().clean()

        employee = Employee(**cleaned_data)

        if self.instance and self.instance.pk:
            employee.id = self.instance.pk

        if employee.workplace:
            try:
                validate_workplace_availability(employee)
                validate_no_dev_tester(employee)
            except ValidationError as e:
                self.add_error('workplace', {e})

        return cleaned_data


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    form = EmployeeAdminForm
    list_display = ['first_name', 'last_name', 'workplace', 'display_skills']

    def display_skills(self, obj):
        return obj.get_skills_display()

    display_skills.short_description = 'Навыки'


admin.site.register(Skill)
admin.site.register(EmployeeSkill)
admin.site.register(EmployeeGallery)