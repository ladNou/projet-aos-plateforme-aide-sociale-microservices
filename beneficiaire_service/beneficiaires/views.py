from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from .models import Beneficiaire
from .serializers import BeneficiaireSerializer
import random
from datetime import datetime
from rest_framework.permissions import IsAuthenticated

class BeneficiaireViewSet(viewsets.ModelViewSet):
    queryset = Beneficiaire.objects.all()
    serializer_class = BeneficiaireSerializer
    permission_classes = [AllowAny]
    
    def generate_numero_inscription(self):
        """Génère un numéro d'inscription unique"""
        year = datetime.now().year
        random_num = random.randint(10000, 99999)
        return f"BEN-{year}-{random_num}"
    
    def create(self, request, *args, **kwargs):
        data = request.data.copy()
        
        # Generate unique registration number
        numero = self.generate_numero_inscription()
        while Beneficiaire.objects.filter(numero_inscription=numero).exists():
            numero = self.generate_numero_inscription()
        data['numero_inscription'] = numero
        
        print(f"🔢 Generating registration number: {numero}")  # Debug
        
        serializer = self.get_serializer(data=data)
        if serializer.is_valid():
            beneficiaire = serializer.save(created_by=1)
            print(f"✅ Created beneficiary with number: {beneficiaire.numero_inscription}")
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        print(f"❌ Serializer errors: {serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['patch'])
    def approuver(self, request, pk=None):
        beneficiaire = self.get_object()
        beneficiaire.statut = 'ACTIF'
        beneficiaire.save()
        return Response({'status': 'approuvé'})
    
    @action(detail=False, methods=['get'])
    def par_ville(self, request):
        ville = request.query_params.get('ville', '')
        beneficiaires = self.queryset.filter(ville__icontains=ville)
        serializer = self.get_serializer(beneficiaires, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def par_situation(self, request):
        situation = request.query_params.get('situation', '')
        beneficiaires = self.queryset.filter(situation=situation)
        serializer = self.get_serializer(beneficiaires, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['patch'])
    def changer_statut(self, request, pk=None):
        beneficiaire = self.get_object()
        nouveau_statut = request.data.get('statut')
        if nouveau_statut in ['ACTIF', 'EN_ATTENTE', 'CLOTURE', 'REJETE']:
            beneficiaire.statut = nouveau_statut
            beneficiaire.save()
            return Response({'status': 'Statut mis à jour', 'nouveau_statut': nouveau_statut})
        return Response({'error': 'Statut invalide'}, status=status.HTTP_400_BAD_REQUEST)