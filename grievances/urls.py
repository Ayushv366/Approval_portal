from django.urls import path
from . import views

app_name = 'grievances'

urlpatterns = [
    path('my/', views.my_grievances, name='my_grievances'),
    path('create/', views.create, name='create'),
    path('<int:pk>/', views.detail, name='detail'),
    path('admin/', views.admin_list, name='admin_list'),
    path('admin/<int:pk>/', views.admin_detail, name='admin_detail'),
]
