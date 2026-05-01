from django.contrib import admin
from .models import Aide, Don

@admin.register(Aide)
class AideAdmin(admin.ModelAdmin):
    list_display = ['titre', 'type_aide', 'beneficiaire_nom', 'statut', 'priorite', 'date_demande']
    list_filter = ['statut', 'type_aide', 'priorite']
    search_fields = ['titre', 'beneficiaire_nom', 'description']
    readonly_fields = ['date_demande', 'date_approbation', 'created_at', 'updated_at']

@admin.register(Don)
class DonAdmin(admin.ModelAdmin):
    list_display = ['donateur_nom', 'type_don', 'montant', 'statut', 'date_don']
    list_filter = ['statut', 'type_don', 'donateur_est_anonyme']
    search_fields = ['donateur_nom', 'donateur_email']
    readonly_fields = ['date_don', 'created_at']