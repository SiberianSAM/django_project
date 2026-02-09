from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

# Create your models here.

class Workplace(models.Model):
    table_number = models.IntegerField(
        validators=[MaxValueValidator(10), MinValueValidator(1)],
        verbose_name='Номер рабочего места')
    location = models.CharField(max_length=100, verbose_name='Местоположение')
    description = models.TextField(blank=True, max_length=100)

    def __str__(self):
        return f'Рабочее место: {self.table_number}'

