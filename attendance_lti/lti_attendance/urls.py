# lti_attendance/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('lti/launch/', views.lti_launch, name='lti_launch'),
    path('lti/config.xml', views.lti_config_xml, name='lti_config_xml'),  
    path('test/', views.test_view, name='test_view'),  # Для тестирования
]