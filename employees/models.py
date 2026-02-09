from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from workplaces.models import Workplace
import os
from django.db.models.signals import post_delete, pre_delete
from django.dispatch import receiver
from datetime import date



# Create your models here.
class Skill(models.Model):
    Prof_Choices = [('Тестирование', 'тестирование'), ('Бэкенд', 'бэкенд'), ('Фронтенд', 'фронтенд'),
                    ('Управление проектами', 'управление проектами')]
    name = models.CharField(choices=Prof_Choices, verbose_name='Навыки')

    def __str__(self):
        return f'{self.name}'

class EmployeeSkill(models.Model):
    employee = models.ForeignKey('Employee', on_delete=models.CASCADE)
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE)
    level = models.IntegerField(
        verbose_name="Шкала владения основным навыком от 0 до 10",
        validators=[MinValueValidator(1), MaxValueValidator(10)],
        default=0
    )

    def __str__(self):
        return f'{self.employee} | {self.skill} - {self.level}'

class EmployeeGallery(models.Model):
    employee = models.ForeignKey(
        'Employee',
        on_delete=models.CASCADE,
        verbose_name='Сотрудник',
        related_name='gallery'
    )
    number = models.PositiveIntegerField(default=0, verbose_name='Порядковый номер')
    image = models.ImageField(upload_to='covers/', blank=True, verbose_name='Изображение')

    def __str__(self):
        return f'{self.number} | {self.image}'

@receiver(pre_delete, sender=EmployeeGallery)
def delete_file_on_delete(sender, instance, **kwargs):
    if instance.image:
        try:
            storage = instance.image.storage
            path = instance.image.path
            name = instance.image.name

            if os.path.isfile(path):
                os.remove(path)

            storage.delete(name)
        except FileNotFoundError:
            pass
        except Exception as e:
            print(f'ОШибка при удалении {e}')


class Employee(models.Model):
    Choices = [('male', 'Male'),('female','Female')]
    Prof_Choices = [('Тестирование','тестирование'),('Бэкенд','бэкенд'),('Фронтенд','фронтенд'),('Управление проектами','управление проектами')]
    first_name = models.CharField(max_length=50, verbose_name='Имя сотрудника')
    last_name = models.CharField(max_length=50, verbose_name='Фамилия сотрудника')
    surname = models.CharField(blank=True, max_length=50, verbose_name='Отчество сотрудника')
    sex = models.CharField(choices=Choices, max_length=10, verbose_name='Пол сотрудника')

    skills = models.ManyToManyField(
        Skill,
        through=EmployeeSkill,
        verbose_name='Навыки'
    )

    work_experience = models.DateField(verbose_name='Дата найма сотрудника')
    description = models.TextField(blank=True, max_length=100)

    workplace = models.ForeignKey(
        Workplace,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Рабочее место'
    )

    def __str__(self):
        return f'{self.first_name} {self.last_name} | {self.workplace}'

    def first_image(self):
        if hasattr(self, 'gallery'):
            first_image = self.gallery.order_by('number').first()
            if first_image and first_image.image:
                return self.first_image
        return f'Еще не добавлено ни одного изображения!'

    @property
    def work_days(self):
        if self.work_experience:
            delta = date.today() - self.work_experience
            return delta.days
        else:
            return 0


    def is_tester(self):
        return EmployeeSkill.objects.filter(employee=self, skill__name='Тестирование').exists()

    def is_developer(self):
        return EmployeeSkill.objects.filter(employee=self,
            skill__name__in=['Бэкенд', 'Фронтенд']
        ).exists()

    def get_skills_display(self):
        skills = []
        for emp_skill in EmployeeSkill.objects.filter(employee=self):
            skills.append(f"{emp_skill.skill.name} ({emp_skill.level})")
        return ", ".join(skills) if skills else "Нет навыков"

    def clean(self):
        from .validators import validate_no_dev_tester

        super().clean()

        if self.workplace:
            validate_no_dev_tester(self)

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)