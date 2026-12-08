from django.urls import path
from . import views

app_name = 'schemes'

urlpatterns = [
    path('', views.list_view, name='list'),
    path('directory/', views.public_list, name='public_list'),
    path('<int:pk>/', views.detail, name='detail'),
    path('admin/', views.admin_list, name='admin_list'),
]
