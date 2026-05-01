from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from django.utils import timezone
from .models import Aide, Don
from .serializers import AideSerializer, DonSerializer
import requests
import pika
import json


def send_notification(notification_type, data):
    """Send notification via RabbitMQ"""
    try:
        connection = pika.BlockingConnection(pika.ConnectionParameters(host='localhost'))
        channel = connection.channel()
        channel.queue_declare(queue='notifications', durable=True)
        
        message = {
            'type': notification_type,
            'data': data,
            'timestamp': str(timezone.now())
        }
        
        channel.basic_publish(
            exchange='',
            routing_key='notifications',
            body=json.dumps(message),
            properties=pika.BasicProperties(delivery_mode=2)
        )
        connection.close()
        print(f"📧 Notification sent: {notification_type}")
    except Exception as e:
        print(f"❌ Failed to send notification: {e}")


class AideViewSet(viewsets.ModelViewSet):
    queryset = Aide.objects.all()
    serializer_class = AideSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        """Filter aides by beneficiaire_id if provided in query params"""
        queryset = super().get_queryset()
        beneficiaire_id = self.request.query_params.get('beneficiaire_id')
        if beneficiaire_id:
            queryset = queryset.filter(beneficiaire_id=beneficiaire_id)
        return queryset

    def create(self, request, *args, **kwargs):
        data = request.data.copy()
        serializer = self.get_serializer(data=data)
        if serializer.is_valid():
            aide = serializer.save(created_by=1)
            
            if aide.statut == 'DISTRIBUEE' and aide.beneficiaire_id:
                self.update_beneficiary_stats(aide.beneficiaire_id, aide.montant)
            
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def update_beneficiary_stats(self, beneficiaire_id, montant):
        try:
            ben_response = requests.get(f'http://localhost:8003/api/beneficiaires/{beneficiaire_id}/')
            if ben_response.status_code == 200:
                beneficiary = ben_response.json()
                new_count = (beneficiary.get('nombre_aides') or 0) + 1
                new_total = (beneficiary.get('montant_total_aide') or 0) + (float(montant) if montant else 0)
                
                requests.patch(
                    f'http://localhost:8003/api/beneficiaires/{beneficiaire_id}/',
                    json={'nombre_aides': new_count, 'montant_total_aide': new_total},
                    headers={'Content-Type': 'application/json'}
                )
                print(f"Updated beneficiary {beneficiaire_id}: +1 aide")
        except Exception as e:
            print(f"Error updating beneficiary stats: {e}")

    @action(detail=True, methods=['patch'])
    def approuver(self, request, pk=None):
        aide = self.get_object()
        aide.statut = 'APPROUVEE'
        aide.date_approbation = timezone.now()
        aide.save()
        return Response({'status': 'approuvée'})

    @action(detail=True, methods=['patch'])
    def distribuer(self, request, pk=None):
        aide = self.get_object()
        aide.statut = 'DISTRIBUEE'
        aide.date_distribution = request.data.get('date_distribution', timezone.now().date())
        aide.save()
        
        if aide.beneficiaire_id:
            try:
                ben_response = requests.get(f'http://localhost:8003/api/beneficiaires/{aide.beneficiaire_id}/')
                if ben_response.status_code == 200:
                    beneficiary = ben_response.json()
                    current_count = int(beneficiary.get('nombre_aides') or 0)
                    current_total = float(str(beneficiary.get('montant_total_aide') or 0).replace(',', '.'))
                    new_count = current_count + 1
                    new_total = current_total + (float(aide.montant) if aide.montant else 0)
                    
                    requests.patch(
                        f'http://localhost:8003/api/beneficiaires/{aide.beneficiaire_id}/',
                        json={'nombre_aides': new_count, 'montant_total_aide': new_total},
                        headers={'Content-Type': 'application/json'}
                    )
                    print(f"Updated beneficiary {aide.beneficiaire_id}: +1 aide")
            except Exception as e:
                print(f"Error updating beneficiary stats: {e}")
        
        return Response({'status': 'distribuée'})

    @action(detail=True, methods=['patch'])
    def annuler(self, request, pk=None):
        aide = self.get_object()
        aide.statut = 'ANNULEE'
        aide.save()
        return Response({'status': 'annulée'})

    @action(detail=False, methods=['get'])
    def statistiques(self, request):
        total_aides = self.queryset.count()
        en_attente = self.queryset.filter(statut='EN_ATTENTE').count()
        approuvees = self.queryset.filter(statut='APPROUVEE').count()
        distribuees = self.queryset.filter(statut='DISTRIBUEE').count()
        annulees = self.queryset.filter(statut='ANNULEE').count()
        urgentes = self.queryset.filter(priorite='URGENT').count()
        
        par_type = {
            'ALIMENTAIRE': self.queryset.filter(type_aide='ALIMENTAIRE').count(),
            'FINANCIERE': self.queryset.filter(type_aide='FINANCIERE').count(),
            'MEDICALE': self.queryset.filter(type_aide='MEDICALE').count(),
            'EDUCATIVE': self.queryset.filter(type_aide='EDUCATIVE').count(),
            'HABITAT': self.queryset.filter(type_aide='HABITAT').count(),
            'VETEMENTS': self.queryset.filter(type_aide='VETEMENTS').count(),
            'AUTRE': self.queryset.filter(type_aide='AUTRE').count(),
        }
        
        return Response({
            'total_aides': total_aides,
            'en_attente': en_attente,
            'approuvees': approuvees,
            'distribuees': distribuees,
            'annulees': annulees,
            'urgentes': urgentes,
            'par_type': par_type,
        })


class DonViewSet(viewsets.ModelViewSet):
    queryset = Don.objects.all()
    serializer_class = DonSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        data = request.data.copy()
        if data.get('donateur_est_anonyme') == 'true' or data.get('donateur_est_anonyme') == True:
            data['donateur_nom'] = 'Anonyme'
        
        serializer = self.get_serializer(data=data)
        if serializer.is_valid():
            don = serializer.save(created_by=1)
            if data.get('type_don') in ['ESPECES', 'VIREMENT', 'CHEQUE'] and data.get('montant'):
                don.reçu_emis = True
                don.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['patch'])
    def confirmer_reception(self, request, pk=None):
        don = self.get_object()
        don.statut = 'RECU'
        don.save()
        return Response({'status': 'reçu'})

    @action(detail=True, methods=['post'])
    def affecter_a_beneficiaire(self, request, pk=None):
        don = self.get_object()
        beneficiaire_id = request.data.get('beneficiaire_id')
    
        if not beneficiaire_id:
            return Response({'error': 'beneficiaire_id requis'}, status=400)
    
        aide_data = {
            'titre': f"Don de {don.donateur_nom}",
            'type_aide': 'FINANCIERE' if don.montant else 'AUTRE',
            'description': don.description,
            'montant': don.montant,
            'beneficiaire_id': beneficiaire_id,
            'statut': 'DISTRIBUEE',
            'date_distribution': timezone.now().date(),
        }
    
        aide_serializer = AideSerializer(data=aide_data)
        if aide_serializer.is_valid():
            aide = aide_serializer.save(created_by=1)
            don.aide_id = aide.id
            don.statut = 'AFFECTE'
            don.date_affectation = timezone.now()
            don.save()
        
            # Send notification
            send_notification('donation_affected', {
                'don_id': don.id,
                'donateur_nom': don.donateur_nom,
                'montant': float(don.montant) if don.montant else 0,
                'beneficiaire_id': beneficiaire_id,
                'aide_id': aide.id
            })
        
            # Update beneficiary stats
            try:
                ben_response = requests.get(f'http://localhost:8003/api/beneficiaires/{beneficiaire_id}/')
                if ben_response.status_code == 200:
                    ben = ben_response.json()
                    current_count = int(ben.get('nombre_aides') or 0)
                    current_total = float(str(ben.get('montant_total_aide') or 0))
                    new_count = current_count + 1
                    new_total = current_total + (float(don.montant) if don.montant else 0)
                    
                    requests.patch(
                        f'http://localhost:8003/api/beneficiaires/{beneficiaire_id}/',
                        json={'nombre_aides': new_count, 'montant_total_aide': new_total},
                        headers={'Content-Type': 'application/json'}
                    )
                    print(f"✅ Updated beneficiary: count={new_count}, total={new_total}")
            except Exception as e:
                print(f"❌ Error updating beneficiary stats: {e}")
        
            return Response({'status': 'affecté', 'aide_id': aide.id})
        return Response(aide_serializer.errors, status=400)

    @action(detail=False, methods=['get'])
    def statistiques(self, request):
        from django.db.models import Sum
        
        dons_financiers = self.queryset.filter(type_don__in=['ESPECES', 'VIREMENT', 'CHEQUE'])
        montant_total = dons_financiers.aggregate(total=Sum('montant'))['total'] or 0
        
        par_statut = {
            'EN_ATTENTE': self.queryset.filter(statut='EN_ATTENTE').count(),
            'RECU': self.queryset.filter(statut='RECU').count(),
            'AFFECTE': self.queryset.filter(statut='AFFECTE').count(),
        }
        
        return Response({
            'total_dons': self.queryset.count(),
            'montant_total': float(montant_total),
            'par_statut': par_statut,
        })