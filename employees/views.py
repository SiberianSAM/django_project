from django.shortcuts import render, get_object_or_404
from .models import Employee, EmployeeSkill
from django.db.models import Count
from django.core.paginator import Paginator

from .serializers import EmployeeSerializers
from rest_framework import generics, filters

from django_filters.rest_framework import DjangoFilterBackend
from .filters import EmployeeFilter

# Create your views here.

from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from rest_framework import generics, filters, status
from django_filters.rest_framework import DjangoFilterBackend
from .models import Employee
from .serializers import EmployeeSerializers
from .filters import EmployeeFilter


class EmployeeList(generics.ListCreateAPIView):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializers
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = EmployeeFilter
    ordering_fields = ['work_experience', 'workplace']

    @swagger_auto_schema(
        operation_summary="Получить список сотрудников",
        operation_description="""
        Возвращает список сотрудников с поддержкой:
        - Пагинации
        - Фильтрации по навыкам и стажу
        - Поиска по имени и должности
        - Сортировки по стажу и месту работы

        Примеры запросов:
        - GET /api/employees/ - все сотрудники
        - GET /api/employees/?min_experience=3 - стаж от 3 лет
        - GET /api/employees/?skill=python&ordering=-work_experience - Python разработчики по убыванию стажа
        """,
        manual_parameters=[
            openapi.Parameter(
                name='page',
                in_=openapi.IN_QUERY,
                description='Номер страницы',
                type=openapi.TYPE_INTEGER,
                required=False
            ),
            openapi.Parameter(
                name='search',
                in_=openapi.IN_QUERY,
                description='Поиск по имени, фамилии или должности',
                type=openapi.TYPE_STRING,
                required=False
            ),
            openapi.Parameter(
                name='min_experience',
                in_=openapi.IN_QUERY,
                description='Минимальный стаж работы (в годах)',
                type=openapi.TYPE_INTEGER,
                required=False
            ),
            openapi.Parameter(
                name='max_experience',
                in_=openapi.IN_QUERY,
                description='Максимальный стаж работы (в годах)',
                type=openapi.TYPE_INTEGER,
                required=False
            ),
            openapi.Parameter(
                name='skill',
                in_=openapi.IN_QUERY,
                description='Фильтр по навыкам (ID навыка)',
                type=openapi.TYPE_INTEGER,
                required=False
            ),
            openapi.Parameter(
                name='ordering',
                in_=openapi.IN_QUERY,
                description='Сортировка результатов. Возможные значения: work_experience, -work_experience, workplace, -workplace',
                type=openapi.TYPE_STRING,
                enum=['work_experience', '-work_experience', 'workplace', '-workplace'],
                required=False
            ),
        ],
        responses={
            200: openapi.Response(
                description='Список сотрудников',
                schema=EmployeeSerializers(many=True)
            ),
            400: openapi.Response(
                description='Неверные параметры запроса'
            ),
            401: openapi.Response(
                description='Не авторизован'
            ),
            403: openapi.Response(
                description='Доступ запрещен'
            )
        },
        security=[{'Bearer': []}],
        tags=['Сотрудники']
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_summary="Создать нового сотрудника",
        operation_description="""
        Создает нового сотрудника в системе.

        Требует прав администратора или менеджера.

        Пример тела запроса:
        ```json
        {
            "first_name": "Иван",
            "last_name": "Иванов",
            "surname": "Петрович",
            "sex": "male",
            "work_experience": "2023-01-15",
            "description": "Опытный разработчик",
            "workplace": 1,
            "skills": [1, 2, 3]
        }
        ```
        """,
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['first_name', 'last_name'],
            properties={
                'first_name': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Имя сотрудника',
                    max_length=100
                ),
                'last_name': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Фамилия сотрудника',
                    max_length=100
                ),
                'surname': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Отчество сотрудника',
                    maxLength=100,
                    nullable=True
                ),
                'sex': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Пол сотрудника',
                    enum=['male', 'female'],
                    default='male'
                ),
                'work_experience': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    format=openapi.FORMAT_DATE,
                    description='Дата начала работы (YYYY-MM-DD)'
                ),
                'description': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Описание/биография сотрудника',
                    maxLength=500
                ),
                'workplace': openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description='ID места работы'
                ),
                'skills': openapi.Schema(
                    type=openapi.TYPE_ARRAY,
                    items=openapi.Items(type=openapi.TYPE_INTEGER),
                    description='Список ID навыков сотрудника'
                )
            },
            example={
                "first_name": "Иван",
                "last_name": "Иванов",
                "surname": "Петрович",
                "sex": "male",
                "work_experience": "2023-01-15",
                "description": "Senior Python разработчик",
                "workplace": 1,
                "skills": [1, 2, 3]
            }
        ),
        responses={
            201: openapi.Response(
                description='Сотрудник успешно создан',
                schema=EmployeeSerializers
            ),
            400: openapi.Response(
                description='Неверные данные',
                examples={
                    'application/json': {
                        'first_name': ['Это поле обязательно.'],
                        'work_experience': ['Введите корректную дату.']
                    }
                }
            ),
            401: openapi.Response(
                description='Не авторизован'
            ),
            403: openapi.Response(
                description='Недостаточно прав'
            )
        },
        security=[{'Bearer': []}],
        tags=['Сотрудники']
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class EmployeeDetail(generics.RetrieveUpdateDestroyAPIView):

    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializers

    @swagger_auto_schema(
        operation_summary="Получить информацию о сотруднике",
        operation_description="""
        Возвращает полную информацию о конкретном сотруднике по его ID.

        Включает:
        - Основные данные сотрудника
        - Список навыков с деталями
        - Историю работы
        """,
        responses={
            200: openapi.Response(
                description='Данные сотрудника',
                schema=EmployeeSerializers
            ),
            404: openapi.Response(
                description='Сотрудник не найден'
            ),
            401: openapi.Response(
                description='Не авторизован'
            ),
            403: openapi.Response(
                description='Доступ запрещен'
            )
        },
        security=[{'Bearer': []}],
        tags=['Сотрудники']
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_summary="Обновить данные сотрудника",
        operation_description="""
        Обновляет данные сотрудника.

        Поддерживает частичное обновление (PATCH).
        Требует прав администратора или менеджера.

        Пример тела запроса (PATCH):
        ```json
        {
            "first_name": "Новое имя",
            "workplace": 2,
            "skills": [1, 4, 5]
        }
        ```
        """,
        request_body=EmployeeSerializers,
        responses={
            200: openapi.Response(
                description='Данные успешно обновлены',
                schema=EmployeeSerializers
            ),
            400: openapi.Response(
                description='Неверные данные'
            ),
            401: openapi.Response(
                description='Не авторизован'
            ),
            403: openapi.Response(
                description='Недостаточно прав'
            ),
            404: openapi.Response(
                description='Сотрудник не найден'
            )
        },
        security=[{'Bearer': []}],
        tags=['Сотрудники']
    )
    def put(self, request, *args, **kwargs):
        return super().put(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_summary="Частичное обновление сотрудника",
        operation_description="""
        Частично обновляет данные сотрудника (PATCH).
        Требует прав администратора или менеджера.
        """,
        request_body=EmployeeSerializers,
        responses={
            200: openapi.Response(
                description='Данные успешно обновлены',
                schema=EmployeeSerializers
            ),
            400: openapi.Response(
                description='Неверные данные'
            ),
            401: openapi.Response(
                description='Не авторизован'
            ),
            403: openapi.Response(
                description='Недостаточно прав'
            ),
            404: openapi.Response(
                description='Сотрудник не найден'
            )
        },
        security=[{'Bearer': []}],
        tags=['Сотрудники']
    )
    def patch(self, request, *args, **kwargs):
        return super().patch(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_summary="Удалить сотрудника",
        operation_description="""
        Удаляет сотрудника из системы.

        Требуется права администратора.

        Внимание: операция необратима!
        """,
        responses={
            204: openapi.Response(
                description='Сотрудник успешно удален'
            ),
            401: openapi.Response(
                description='Не авторизован'
            ),
            403: openapi.Response(
                description='Недостаточно прав'
            ),
            404: openapi.Response(
                description='Сотрудник не найден'
            )
        },
        security=[{'Bearer': []}],
        tags=['Сотрудники']
    )
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)




# class EmployeeList(generics.ListCreateAPIView):
#     queryset = Employee.objects.all()
#     serializer_class = EmployeeSerializers
#     filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
#     filterset_class = EmployeeFilter
#     ordering_fields = ['work_experience', 'workplace']
#
# class EmployeeDetail(generics.RetrieveUpdateDestroyAPIView):
#     queryset = Employee.objects.all()
#     serializer_class = EmployeeSerializers


# class EmployeeList(generics.ListCreateAPIView):
#     queryset = Employee.objects.all()
#     serializer_class = EmployeeSerializers
#
#     def get(self, request, pk=None, format=None):
#         if pk is not None:
#             try:
#                 employee = Employee.objects.get(pk=pk)
#                 serializer = EmployeeSerializers(employee)
#                 return Response(serializer.data)
#             except Employee.DoesNotExist:
#                 return Response({'error':'Сотрудник не найден'}, status=status.HTTP_404_NOT_FOUND)
#         else:
#             employee = Employee.objects.all()
#             serializer = EmployeeSerializers(employee, many=True)
#             return Response(serializer.data)
#
#     def post(self, request, format=None):
#         serializer = EmployeeSerializers(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_201_CREATED)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
#
#     def put(self, request, pk, *args, **kwargs):
#         try:
#             employee = Employee.objects.get(pk=pk)
#         except Employee.DoesNotExist:
#             return Response({'error': 'Сотрудник не найден'}, status=status.HTTP_404_NOT_FOUND)
#
#         serializer = EmployeeSerializers(employee, data=request.data, partial=True)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_200_OK)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
#
#     def delete(self, request, pk, *args, **kwargs):
#         try:
#             employee = Employee.objects.get(pk=pk)
#         except Employee.DoesNotExist:
#             return Response({'error': 'Сотрудник не найден'}, status=status.HTTP_404_NOT_FOUND)
#
#         employee.delete()
#         return Response(status=status.HTTP_204_NO_CONTENT)


def index(request):
    employees = Employee.objects.order_by('-work_experience').all()
    total_employees = Employee.objects.aggregate(
        total = Count('id')
    )

    for empl in employees:
        first_image = empl.gallery.order_by('number').first()
        empl.first_image = first_image
        empl.firs_gallery_image_obj = first_image

    return render(request, 'index.html', {
        'featured_employees': employees,
        'total_employees': total_employees['total']

    })


def employee_list(request):
    all_employees = Employee.objects.order_by('-work_experience').all()

    paginator = Paginator(all_employees, 3)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    for empl in page_obj:
        first_image = empl.gallery.order_by('number').first()
        empl.first_image = first_image
        empl.firs_gallery_image_obj = first_image

    return render(request, 'employees_list.html', {
        'page_obj': page_obj,
        'employee': all_employees,
    }
)


def employee_detail(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    skills = EmployeeSkill.objects.all()
    first_image = employee.gallery.order_by('number').first()
    all_image = employee.gallery.all()

    return render(request, 'employees_detai.html', {
        'employee': employee,
        'skills_with_levels': skills,
        'first_image': first_image,
        'all_image': all_image
    })

