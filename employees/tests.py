from django.test import TestCase
from zmq.backend import first
from .models import Employee, Skill, EmployeeSkill
from workplaces.models import Workplace
from django.urls import reverse
from django.test import TestCase, Client
from django.contrib.auth.models import User
from .validators import validate_no_dev_tester, validate_workplace_availability
from django.core.exceptions import ValidationError
from datetime import date



class TestEmployeeAccess(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            email='test@example.com'
        )

        self.employee = Employee.objects.create(
            id=1,
            first_name='Иван',
            last_name='Петров',
            sex='male',
            work_experience=date(2020, 1, 15)
        )

        self.client = Client()
        self.client.force_login(self.user)

    def test_logged_employee_page(self):
        url = f'/employees/{self.employee.id}/'
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        if response.status_code == 200:
            if hasattr(response, 'context'):
                self.assertIn('employee', response.context)
                self.assertEqual(response.context['employee'], self.employee)


    # Недоступны неавторизованым пользователям
    def test_employees_detail_page_1(self):
        url = '/employees/{self.employee.id}/'
        self.client.logout()
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_index_page(self):
        url = ''
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

        # Проверка контекста, отображается общее число сотрудников и их карточки
    def test_index_context_total_employees(self):
        url = ''
        response = self.client.get(url)
        self.assertIn('total_employees', response.context)

    def test_index_context_featured_employees(self):
        url = ''
        response = self.client.get(url)
        self.assertIn('featured_employees', response.context)

    def test_employees_page(self):
        response = self.client.get(reverse('employees_list'))
        self.assertEqual(response.status_code, 200)

    def test_employees_page_context(self):
        response = self.client.get(reverse('employees_list'))
        self.assertIn('employee', response.context)





class ValidatorTests(TestCase):
    def setUp(self):
        self.table1 = Workplace.objects.create(
            table_number=1,
            location='Офис 101',
            description='Стол 1'
        )

        self.table2 = Workplace.objects.create(
            table_number=2,
            location='Офис 101',
            description='Стол 2'
        )

        self.table3 = Workplace.objects.create(
            table_number=3,
            location='Офис 101',
            description='Стол 3'
        )

        self.skill_testing = Skill.objects.create(name='Тестирование')
        self.skill_backend = Skill.objects.create(name='Бэкенд')
        self.skill_frontend = Skill.objects.create(name='Фронтенд')


        self.tester = Employee.objects.create(
            id=2,
            first_name='Анна',
            last_name='Тестова',
            sex='female',
            work_experience=date(2021, 3, 20),
            workplace=self.table1
        )

        self.developer = Employee.objects.create(
            id=3,
            first_name='Иван',
            last_name='Разработчиков',
            sex='male',
            work_experience=date(2020, 1, 15),
            workplace=self.table2
        )

        EmployeeSkill.objects.create(
            employee=self.tester,
            skill=self.skill_testing,
            level=8
        )

        EmployeeSkill.objects.create(
            employee=self.developer,
            skill=self.skill_backend,
            level=9
        )

    def test_validate_no_dev_tester_conflict(self):
        try:
            validate_no_dev_tester(self.tester)
        except ValidationError as e:
            print(f"Сообщение об ошибке: {e}")


    def test_validate_no_tester_dev_conflict(self):
        try:
            validate_no_dev_tester(self.developer)
        except ValidationError as e:
            print(f"Сообщение об ошибке: {e}")

    def test_validate_no_dev_tester_no_conflict(self):
        dev_on_table3 = Employee.objects.create(
            id=4,
            first_name='Сергей',
            last_name='Программистов',
            sex='male',
            work_experience=date(2022, 1, 10),
            workplace=self.table3
        )

        EmployeeSkill.objects.create(
            employee=dev_on_table3,
            skill=self.skill_frontend,
            level=7
        )

        try:
            validate_no_dev_tester(dev_on_table3)
            print(Employee.objects.all())
        except ValidationError as e:
            print(f"Сообщение об ошибке: {e}")
