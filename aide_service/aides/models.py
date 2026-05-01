from django.db import models

class Aide(models.Model):
    TYPE_CHOICES = [
        ('FINANCIERE', 'Aide financière'),
        ('ALIMENTAIRE', 'Aide alimentaire'),
        ('MEDICALE', 'Aide médicale'),
        ('EDUCATIVE', 'Aide éducative'),
        ('HABITAT', 'Aide au logement'),
        ('VETEMENTS', 'Vêtements'),
        ('AUTRE', 'Autre'),
    ]
    
    STATUT_CHOICES = [
        ('EN_ATTENTE', 'En attente'),
        ('APPROUVEE', 'Approuvée'),
        ('DISTRIBUEE', 'Distribuée'),
        ('ANNULEE', 'Annulée'),
        ('EN_COURS', 'En cours'),
    ]
    
    PRIORITE_CHOICES = [
        ('URGENT', 'Urgent'),
        ('ELEVEE', 'Haute'),
        ('MOYENNE', 'Moyenne'),
        ('BASSE', 'Basse'),
    ]
    
    titre = models.CharField(max_length=200)
    type_aide = models.CharField(max_length=50, choices=TYPE_CHOICES)
    description = models.TextField(blank=True)
    montant = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    quantite = models.IntegerField(null=True, blank=True)
    unite = models.CharField(max_length=50, blank=True)
    
    beneficiaire_id = models.IntegerField(null=True, blank=True)
    beneficiaire_nom = models.CharField(max_length=200, blank=True)
    
    association_id = models.IntegerField(null=True, blank=True)
    association_nom = models.CharField(max_length=200, blank=True)
    
    date_demande = models.DateTimeField(auto_now_add=True)
    date_approbation = models.DateTimeField(null=True, blank=True)
    date_distribution = models.DateField(null=True, blank=True)
    date_expiration = models.DateField(null=True, blank=True)
    
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='EN_ATTENTE')
    priorite = models.CharField(max_length=20, choices=PRIORITE_CHOICES, default='MOYENNE')
    
    justificatif_url = models.URLField(blank=True)
    observations = models.TextField(blank=True)
    
    created_by = models.IntegerField(null=True, blank=True, default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.titre} - {self.type_aide} - {self.statut}"


class Don(models.Model):
    TYPE_CHOICE = [
        ('ESPECES', 'Espèces'),
        ('VIREMENT', 'Virement bancaire'),
        ('CHEQUE', 'Chèque'),
        ('DON_MATERIEL', 'Don matériel'),
        ('DON_NATURE', 'Don en nature'),
    ]
    
    STATUT_CHOICES = [
        ('EN_ATTENTE', 'En attente'),
        ('RECU', 'Reçu'),
        ('AFFECTE', 'Affecté'),
        ('ANNULE', 'Annulé'),
    ]
    
    montant = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    description = models.TextField(blank=True)
    type_don = models.CharField(max_length=50, choices=TYPE_CHOICE)
    
    donateur_nom = models.CharField(max_length=200, blank=True)
    donateur_prenom = models.CharField(max_length=200, blank=True)
    donateur_email = models.EmailField(blank=True)
    donateur_telephone = models.CharField(max_length=20, blank=True)
    donateur_est_anonyme = models.BooleanField(default=False)
    
    association_id = models.IntegerField(null=True, blank=True)
    association_nom = models.CharField(max_length=200, blank=True)
    
    date_don = models.DateTimeField(auto_now_add=True)
    date_affectation = models.DateTimeField(null=True, blank=True)
    
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='EN_ATTENTE')
    reçu_emis = models.BooleanField(default=False)
    reçu_url = models.URLField(blank=True)
    
    aide_id = models.IntegerField(null=True, blank=True)
    
    created_by = models.IntegerField(null=True, blank=True, default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        if self.montant:
            return f"{self.type_don} - {self.montant} DA"
        return f"{self.type_don}"