from django.db import models

class Association(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'En attente'),
        ('APPROVED', 'Approuvée'),
        ('REJECTED', 'Rejetée'),
        ('SUSPENDED', 'Suspendue'),
    ]
    
    TYPE_CHOICES = [
        ('CARITATIVE', 'Caritative'),
        ('CULTURELLE', 'Culturelle'),
        ('SPORTIVE', 'Sportive'),
        ('EDUCATIVE', 'Éducative'),
        ('SANTE', 'Santé'),
        ('AUTRE', 'Autre'),
    ]
    
    nom = models.CharField(max_length=200)
    sigle = models.CharField(max_length=50, blank=True, null=True)
    type_association = models.CharField(max_length=50, choices=TYPE_CHOICES, default='CARITATIVE')
    description = models.TextField(blank=True, null=True)
    adresse = models.TextField(blank=True, null=True)
    ville = models.CharField(max_length=100, blank=True, null=True)
    code_postal = models.CharField(max_length=10, blank=True, null=True)
    telephone = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    site_web = models.URLField(blank=True, null=True)
    num_agrement = models.CharField(max_length=100, unique=True)
    date_creation = models.DateField(null=True, blank=True)
    president_nom = models.CharField(max_length=100, blank=True, null=True)
    president_prenom = models.CharField(max_length=100, blank=True, null=True)
    president_telephone = models.CharField(max_length=20, blank=True, null=True)
    president_email = models.EmailField(blank=True, null=True)
    statut = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    date_demande = models.DateTimeField(auto_now_add=True)
    date_approbation = models.DateTimeField(null=True, blank=True)
    created_by = models.IntegerField(help_text="ID de l'utilisateur qui a créé", null=True, blank=True, default=1)
    
    def __str__(self):
        return self.nom
