from django.urls import path
from . import views

app_name = 'compliance'

urlpatterns = [
    path('my/', views.my_compliance, name='my_compliance'),
    path('my/create/', views.create_record, name='create_record'),
    path('my/<int:pk>/renew/', views.renew_record, name='renew_record'),
    path('admin/rules/', views.admin_rules, name='admin_rules'),
]
