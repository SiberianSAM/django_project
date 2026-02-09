from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from .models import Employee, EmployeeSkill
from workplaces.models import Workplace



def validate_no_dev_tester(employee):
    if not employee.workplace:
        return

    is_tester = employee.is_tester()
    is_developer = employee.is_developer()

    if not (is_tester or is_developer):
        return

    current_table_number = employee.workplace.table_number

    neighbor_tables = [
        current_table_number - 1,
        current_table_number + 1
    ]

    neighbor_workplaces = Workplace.objects.filter(table_number__in=neighbor_tables)

    for workplace in neighbor_workplaces:
        neighbors = Employee.objects.filter(workplace=workplace).exclude(
            id=employee.id if employee.id else None
        ).prefetch_related('employeeskill_set__skill')

        for neighbor in neighbors:
            neighbor_is_tester = neighbor.is_tester()
            neighbor_is_developer = neighbor.is_developer()

            if (is_tester and neighbor_is_developer) or (is_developer and neighbor_is_tester):
                employee_skills = employee.get_skills_display()
                neighbor_skills = neighbor.get_skills_display()

                conflict_details = []
                if is_tester:
                    conflict_details.append(f"{employee} (тестировщик)")
                if is_developer:
                    conflict_details.append(f"{employee} (разработчик)")
                if neighbor_is_tester:
                    conflict_details.append(f"{neighbor} (тестировщик)")
                if neighbor_is_developer:
                    conflict_details.append(f"{neighbor} (разработчик)")

                raise ValidationError({
                    'workplace': _(
                        f'НАРУШЕНИЕ ПРАВИЛ РАССАДКИ!\n\n'
                        f'Сотрудник: {employee.first_name} {employee.last_name}\n'
                        f'Навыки: {employee_skills}\n'
                        f'Стол: №{employee.workplace.table_number}\n\n'
                        f'Соседний сотрудник: {neighbor.first_name} {neighbor.last_name}\n'
                        f'Навыки: {neighbor_skills}\n'
                        f'Стол: №{neighbor.workplace.table_number}\n\n'
                        f'Правило: Тестировщики и разработчики не могут сидеть рядом.\n'
                        f'Конфликт: {", ".join(conflict_details)}'
                    )
                })

def validate_workplace_availability(employee):
    if not employee.workplace:
        return

    existing_employee = Employee.objects.filter(
        workplace=employee.workplace
    ).exclude(
        id=employee.id if employee.id else None
    ).first()

    if existing_employee:
        existing_skills = existing_employee.get_skills_display()

        raise ValidationError({
            'workplace': _(
                f'Рабочее место №{employee.workplace.table_number} уже занято!\n\n'
                f'Занято сотрудником: {existing_employee.first_name} {existing_employee.last_name}\n'
                f'Навыки: {existing_skills}\n\n'
                f'Пожалуйста, выберите другое рабочее место.'
            )
        })