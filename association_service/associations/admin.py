from django.contrib import admin
from .models import Association

@admin.register(Association)
class AssociationAdmin(admin.ModelAdmin):
    list_display = ['nom', 'ville', 'type_association', 'statut', 'date_demande']
    list_filter = ['statut', 'type_association', 'ville']
    search_fields = ['nom', 'sigle', 'num_agrement']
    readonly_fields = ['date_demande', 'date_approbation']
