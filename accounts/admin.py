from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User, UserProfile


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Portal Role', {'fields': ('role', 'email_verified', 'phone')}),
    )
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'email_verified', 'is_staff')
    list_filter = ('role', 'email_verified', 'is_staff', 'is_active')


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'department', 'employee_id', 'designation')
    search_fields = ('user__username', 'user__email', 'employee_id')
