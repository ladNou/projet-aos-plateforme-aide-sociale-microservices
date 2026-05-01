from rest_framework import serializers
from .models import Aide, Don

class AideSerializer(serializers.ModelSerializer):
    class Meta:
        model = Aide
        fields = '__all__'
        read_only_fields = ['id', 'date_demande', 'created_at', 'updated_at']

class DonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Don
        fields = '__all__'
        read_only_fields = ['id', 'date_don', 'created_at']