from django.db import models

class Beneficiaire(models.Model):
    SEXE_CHOICES = [
        ('M', 'Masculin'),
        ('F', 'Féminin'),
    ]
    
    SITUATION_CHOICES = [
        ('CHOMEUR', 'Chômeur'),
        ('SALARIE', 'Salarié'),
        ('RETRAITE', 'Retraité'),
        ('SANS_EMPLOI', 'Sans emploi'),
        ('ETUDIANT', 'Étudiant'),
        ('HANDICAPE', 'Personne handicapée'),
    ]
    
    STATUT_CHOICES = [
        ('ACTIF', 'Actif'),
        ('EN_ATTENTE', 'En attente'),
        ('CLOTURE', 'Clôturé'),
        ('REJETE', 'Rejeté'),
    ]
    
    # Informations personnelles
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    date_naissance = models.DateField()
    lieu_naissance = models.CharField(max_length=100, blank=True)
    sexe = models.CharField(max_length=1, choices=SEXE_CHOICES)
    nationalite = models.CharField(max_length=50, default='Algérienne')
    
    # Contact
    telephone = models.CharField(max_length=20)
    telephone_secondaire = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    adresse = models.TextField()
    ville = models.CharField(max_length=100)
    code_postal = models.CharField(max_length=10, blank=True)
    wilaya = models.CharField(max_length=50)
    
    # Situation
    situation = models.CharField(max_length=50, choices=SITUATION_CHOICES, default='CHOMEUR')
    profession = models.CharField(max_length=100, blank=True)
    revenu_mensuel = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    nombre_enfants = models.IntegerField(default=0)
    nombre_personnes_charge = models.IntegerField(default=1)
    
    # Informations sociales
    numero_inscription = models.CharField(max_length=50, unique=True, blank=True, null=True)
    date_inscription = models.DateTimeField(auto_now_add=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='EN_ATTENTE')
    observations = models.TextField(blank=True)
    
    # Documents
    piece_identite = models.URLField(blank=True)
    justificatif_domicile = models.URLField(blank=True)
    certificat_medical = models.URLField(blank=True)
    
    # Aides reçues
    montant_total_aide = models.DecimalField(max_digits=20, decimal_places=2, default=0)
    nombre_aides = models.IntegerField(default=0)
    derniere_aide_date = models.DateField(null=True, blank=True)
    
    # Association référente
    association_id = models.IntegerField(null=True, blank=True, help_text="ID de l'association qui suit ce bénéficiaire")
    
    # Audit
    created_by = models.IntegerField(null=True, blank=True, default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.prenom} {self.nom} - {self.numero_inscription}"
    
    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}"