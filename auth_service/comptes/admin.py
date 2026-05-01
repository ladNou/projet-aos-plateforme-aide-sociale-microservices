from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Compte

class CompteAdmin(UserAdmin):
    list_display = ['username', 'email', 'nom', 'prenom', 'role', 'is_active']
    list_filter = ['role', 'is_active']
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Informations personnelles', {'fields': ('nom', 'prenom', 'email', 'telephone', 'adresse')}),
        ('Permissions', {'fields': ('role', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'role'),
        }),
    )
    search_fields = ['username', 'email', 'nom']
    ordering = ['username']

admin.site.register(Compte, CompteAdmin)