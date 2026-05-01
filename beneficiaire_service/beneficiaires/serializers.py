from rest_framework import serializers
from .models import Beneficiaire

class BeneficiaireSerializer(serializers.ModelSerializer):
    nom_complet = serializers.ReadOnlyField()
    
    class Meta:
        model = Beneficiaire
        fields = '__all__'
        read_only_fields = ['id', 'date_inscription', 'created_at', 'updated_at']