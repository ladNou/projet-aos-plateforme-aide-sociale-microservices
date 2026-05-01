from rest_framework import serializers
from .models import Association

class AssociationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Association
        fields = '__all__'
        read_only_fields = ['id', 'date_demande', 'date_approbation', 'created_by', 'statut']
