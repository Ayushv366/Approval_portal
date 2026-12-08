from django.urls import path
from . import views

app_name = 'industries'

urlpatterns = [
    path('', views.list_view, name='list'),
    path('create/', views.create, name='create'),
    path('<int:pk>/', views.detail, name='detail'),
    path('<int:pk>/edit/', views.edit, name='edit'),
]
