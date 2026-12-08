from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Roles(models.TextChoices):
        INDUSTRIALIST = 'industrialist', 'Industrialist'
        OFFICER = 'officer', 'Government Officer'
        INSPECTOR = 'inspector', 'Inspector'
        ADMIN = 'admin', 'Super Administrator'

    role = models.CharField(max_length=20, choices=Roles.choices, default=Roles.INDUSTRIALIST)
    email = models.EmailField(unique=True)
    email_verified = models.BooleanField(default=False)
    phone = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    @property
    def is_industrialist(self):
        return self.role == self.Roles.INDUSTRIALIST

    @property
    def is_officer(self):
        return self.role == self.Roles.OFFICER

    @property
    def is_inspector(self):
        return self.role == self.Roles.INSPECTOR

    @property
    def is_admin_role(self):
        return self.role == self.Roles.ADMIN


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    department = models.ForeignKey(
        'departments.Department', on_delete=models.SET_NULL, null=True, blank=True, related_name='staff'
    )
    employee_id = models.CharField(max_length=50, blank=True)
    designation = models.CharField(max_length=100, blank=True)
    organization = models.CharField(max_length=200, blank=True)
    address = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Profile: {self.user.username}"
