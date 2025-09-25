# lti_attendance/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('lti/launch/', views.lti_launch, name='lti_launch'),
    path('test/', views.test_view, name='test_view'),  # Для тестирования
]