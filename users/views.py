"""
- create: ouvert (AllowAny) pour l'inscription
- list: réservé admin
- retrieve/update/destroy: soi-même ou admin
"""
from rest_framework import viewsets
from .models import User
from .serializers import UserSerializer
from .permissions import IsSelfOrAdmin 
from rest_framework import permissions

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

    #si on ne redéfini pas la méthode get_permissions, on aura les permissions par défaut donc juste IsAuthenticated
    #ça retourne une liste d'instances de permissions
    def get_permissions(self):
        """Permissions par action pour sécuriser l'accès aux profils"""
        if self.action == 'create':
            #tout le monde même non connecté
            return [permissions.AllowAny()]
        if self.action == 'list':
            return [permissions.IsAdminUser()]
        if self.action in ['update', 'partial_update', 'destroy', 'retrieve']:
            return [IsSelfOrAdmin()]
        
        #toutes les autres actions retournent IsAuthenticated
        return [permissions.IsAuthenticated()]



