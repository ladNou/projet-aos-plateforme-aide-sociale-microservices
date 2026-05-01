from django.contrib import admin
from .models import Beneficiaire

@admin.register(Beneficiaire)
class BeneficiaireAdmin(admin.ModelAdmin):
    list_display = ['numero_inscription', 'nom', 'prenom', 'ville', 'situation', 'statut', 'date_inscription']
    list_filter = ['statut', 'situation', 'ville', 'sexe']
    search_fields = ['nom', 'prenom', 'numero_inscription', 'telephone']
    readonly_fields = ['numero_inscription', 'date_inscription', 'created_at', 'updated_at']
    fieldsets = (
        ('Informations personnelles', {
            'fields': ('nom', 'prenom', 'date_naissance', 'lieu_naissance', 'sexe', 'nationalite')
        }),
        ('Contact', {
            'fields': ('telephone', 'telephone_secondaire', 'email', 'adresse', 'ville', 'code_postal', 'wilaya')
        }),
        ('Situation', {
            'fields': ('situation', 'profession', 'revenu_mensuel', 'nombre_enfants', 'nombre_personnes_charge')
        }),
        ('Suivi', {
            'fields': ('numero_inscription', 'statut', 'observations', 'association_id')
        }),
        ('Aides', {
            'fields': ('montant_total_aide', 'nombre_aides', 'derniere_aide_date')
        }),
    )