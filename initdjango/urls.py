"""
URL configuration for initdjango project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.contrib import admin
from django.urls import path, include
from django.conf.urls.static import static
# import debug_toolbar
from employees import views
from pygments.lexer import using
from rest_framework_simplejwt.views import TokenObtainPairView

from django.contrib import admin
from django.urls import path, include
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi



# from workplaces import views

# urlpatterns = [
#     path('admin/', admin.site.urls),
#     # path('__debug__/', include(debug_toolbar.urls)), # Для дебага
#     path('', views.index, name='index'),
#     path('employees/', views.employee_list, name='employees_list'),
#     path('employees/<int:pk>/', views.employee_detail, name='employees_detail'),
#     path('api/', include('employees.urls')),
#     path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
#     # path('api-token/', auth_view.obtain_auth_token),
#
# ]

# if settings.DEBUG:
#     urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
#     urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

schema_view = get_schema_view(
    openapi.Info(
        title="API",
        default_version='v1',
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0)),
    path('', views.index, name='index'),
    path('employees/', views.employee_list, name='employees_list'),
    path('employees/<int:pk>/', views.employee_detail, name='employees_detail'),
    path('api/', include('employees.urls')),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
]

# if settings.DEBUG:
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
