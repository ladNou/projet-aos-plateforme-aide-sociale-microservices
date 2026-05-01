from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.utils import timezone

class CompteManager(BaseUserManager):
    def create_user(self, username, email, password=None, role='LECTEUR', **extra_fields):
        if not email:
            raise ValueError('L\'email est obligatoire')
        if not username:
            raise ValueError('Le nom d\'utilisateur est obligatoire')
        
        email = self.normalize_email(email)
        user = self.model(
            username=username,
            email=email,
            role=role,
            **extra_fields
        )
        user.set_password(password)
        user.save(using=self._db)
        
        from django.contrib.auth.models import Group
        if role == 'BIBLIOTHECAIRE':
            group, _ = Group.objects.get_or_create(name='Bibliothecaire')
        else:
            group, _ = Group.objects.get_or_create(name='Lecteur')
        user.groups.add(group)
        
        return user
    
    def create_superuser(self, username, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'BIBLIOTHECAIRE')
        return self.create_user(username, email, password, **extra_fields)

class Compte(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = [
        ('LECTEUR', 'Lecteur'),
        ('BIBLIOTHECAIRE', 'Bibliothécaire'),
        ('ADMIN', 'Administrateur'),
    ]
    
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True)
    nom = models.CharField(max_length=100, blank=True)
    prenom = models.CharField(max_length=100, blank=True)
    telephone = models.CharField(max_length=20, blank=True)
    adresse = models.TextField(blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='LECTEUR')
    
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)
    last_login = models.DateTimeField(null=True, blank=True)
    
    objects = CompteManager()
    
    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['email']
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    def has_perm(self, perm, obj=None):
        return self.is_superuser
    
    def has_module_perms(self, app_label):
        return self.is_superuser