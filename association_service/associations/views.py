from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from .models import Association
from .serializers import AssociationSerializer
from rest_framework.permissions import IsAuthenticated

class AssociationViewSet(viewsets.ModelViewSet):
    queryset = Association.objects.all()
    serializer_class = AssociationSerializer
    permission_classes = [AllowAny]   # Changed from AllowAny


    
    def create(self, request, *args, **kwargs):
        # Remove any authentication-related data
        data = request.data.copy()
        if 'created_by' in data:
            del data['created_by']
        
        serializer = self.get_serializer(data=data)
        if serializer.is_valid():
            # Set a default created_by value
            serializer.save(created_by=1)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)