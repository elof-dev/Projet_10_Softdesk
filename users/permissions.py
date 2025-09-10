"""Permissions spécifiques de l'app Users."""
from rest_framework import permissions

class IsSelfOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        # refus si non authentifié, sinon retourne True
        return request.user.is_authenticated

    #Si has_permission est True, on vérifie les permissions sur l'objet et si ok, retourne True
    """Autorise l'accès si l'utilisateur cible est lui-même ou un admin."""
    def has_object_permission(self, request, view, obj):
        return obj == request.user or request.user.is_staff