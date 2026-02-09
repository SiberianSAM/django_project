# Создание суперпользователя для адмики (дальше по инструкции в консоли)
python manage.py createsuperuser 

# Создание проекта
django-admin startproject initdjango

# Создание приложений (моделей) в проекте
python manage.py startapp workplaces (employees)

# Создание миграций (обновлений) моделей
python manage.py makemigrations workplaces (employees)
python manage.py migrate

# Запуск проекта 
python manage.py runserver

# Сбор контейнера и запуск
docker-compose up --build

# Остановка контейнера
docker-compose down
