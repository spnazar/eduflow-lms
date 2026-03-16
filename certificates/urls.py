from django.urls import path
from . import views

app_name = 'certificates'

urlpatterns = [
    path('', views.certificate_list, name='list'),
    path('verify/<uuid:uid>/', views.certificate_verify, name='verify'),
    path('download/<uuid:uid>/', views.certificate_download, name='download'),
]
