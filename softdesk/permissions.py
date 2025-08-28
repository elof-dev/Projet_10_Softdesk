"""Permissions personnalisées :

- IsUser: exige un utilisateur authentifié
- IsProjectContributor: accès autorisé si auteur ou contributeur du projet lié
- IsAuthor: modification réservée à l'auteur de l'objet uniqument
"""
# from rest_framework import permissions
# from users.models import Contributor

# class IsUser(permissions.BasePermission):
#     """Autorise tout utilisateur authentifié."""
#     def has_permission(self, request, view):
#         return request.user and request.user.is_authenticated

# class IsProjectContributor(permissions.BasePermission):
#     """Autorise l'accès si l'utilisateur est contributeur ou auteur du projet"""
#     def is_contributor(self, user, project):
#         for contributor in Contributor.objects.filter(project_id=project.id):
#             if user == contributor.user_id:
#                 return True
#         return False

# class IsAuthor(permissions.BasePermission):
#     """Autorise uniquement l'auteur de l'objet"""
#     def has_object_permission(self, request, view, obj):
#         return hasattr(obj, 'author') and obj.author == request.user
from rest_framework.permissions import BasePermission
from .models import Project, Contributor

class IsProjectContributor(BasePermission):
    """Autorise l'accès si l'utilisateur est contributeur ou auteur du projet"""
    def is_contributor(self, user, project):
        if not user or not user.is_authenticated or not project:
            return False
        # Auteur accepté comme "contributeur"
        if getattr(project, 'author', None) == user:
            return True
        return Contributor.objects.filter(project_id=project, user_id=user).exists()

class ContributorPermission(BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        project = Project.objects.filter(id=view.kwargs.get('projects_pk')).first()
        if not project:
            return False

        if view.action in ['retrieve', 'list']:
            return IsProjectContributor().is_contributor(request.user, project)
        elif view.action in ['update', 'partial_update', 'create', 'destroy']:
            return request.user == project.author

class ProjectPermission(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        if view.action in ['retrieve', 'list']:
            return IsProjectContributor().is_contributor(request.user, obj)
        elif view.action in ['update', 'partial_update', 'destroy']:
            return request.user == obj.author
        return False

class IssuePermission(BasePermission):
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False

        if view.action in ['retrieve', 'list', 'create']:
            return IsProjectContributor().is_contributor(request.user, obj.project)
        elif view.action in ['update', 'partial_update', 'destroy']:
            return request.user == obj.author
        return False

class CommentPermission(BasePermission):
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False

        if view.action in ['retrieve', 'list', 'create']:
            return IsProjectContributor().is_contributor(request.user, obj.issue.project)
        elif view.action in ['update', 'partial_update', 'destroy']:
            return request.user == obj.author
        return False