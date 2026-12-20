from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


class CustomUserAdmin(UserAdmin):
    list_display = ['email', 'username', 'first_name', 'last_name', 'is_staff']
    search_fields = ['email', 'username', 'first_name', 'last_name']
    ordering = ['email']
    readonly_fields = ['last_login', 'date_joined']
    add_fieldsets = [
        (None, {'fields': ['email', 'username', 'password1', 'password2']}),
    ]


admin.site.register(User, CustomUserAdmin)
