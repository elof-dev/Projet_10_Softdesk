from rest_framework import viewsets
from django.db import models
from .models import Project, Issue, Comment
from .serializers import (ProjectSerializer, IssueSerializer, CommentSerializer)
from .permissions import IsProjectContributorOrAuthor


class ProjectViewSet(viewsets.ModelViewSet):

    # queryset = Project.objects.all()
    serializer_class = ProjectSerializer
    permission_classes = [IsProjectContributorOrAuthor]

    # surcharge de get_queryset car on veut filtrer les projets en fonction de l'utilisateur
    def get_queryset(self):
        """Filtre : seuls les projets où l'utilisateur est auteur ou contributeur"""
        user = self.request.user
        if not user.is_authenticated:
            return Project.objects.none()
        return Project.objects.filter(
            # l'objet Q est utilisé pour créer des requêtes avec des opérateurs OR (|)
            models.Q(author=user) | models.Q(contributors_project=user)
        ).distinct() # évite les doublons si l'utilisateur est à la fois auteur et contributeur

    def perform_create(self, serializer):
            # On crée le projet en assignant l'utilisateur connecté comme auteur
            project = serializer.save(author=self.request.user)
            # s'assure que l'auteur devient contributeur
            #sans ça j'ai une erreur car il attend un auteur mais j'ai mis auteur read_only
            #donc il ajoute l'auteur comme contributeur
            project.contributors_project.add(self.request.user)

    #sans cette méthode, lors d'un patch, les contributeurs seraient écrasés et donc l'auteur
    def perform_update(self, serializer):
        # sauvegarde les champs fournis par le serializer
        project = serializer.save()
        # si le body contient "contributors", on ajoute les nouveaux sans supprimer les existants (pour éviter surtout de supprimer l'auteur)
        contributors_project = serializer.validated_data.get('contributors_project', None)
        if contributors_project is not None:
            project.contributors_project.add(*contributors_project)
        # s'assure que l'auteur reste contributeur
        project.contributors_project.add(project.author)

class IssueViewSet(viewsets.ModelViewSet):

    # explication queryset : 
    # queryset = Issue.objects.all()
    serializer_class = IssueSerializer
    permission_classes = [IsProjectContributorOrAuthor]

    # surcharge de get_queryset car on veut filtrer les issues en fonction de l'utilisateur
    def get_queryset(self):
        """Filtre : seules les issues des projets accessibles"""
        user = self.request.user
        if not user.is_authenticated:
            return Issue.objects.none()
        return Issue.objects.filter(
            models.Q(project__author=user) | models.Q(project__contributors_project=user)
        ).distinct()

    def perform_create(self, serializer):
            serializer.save(author=self.request.user)

class CommentViewSet(viewsets.ModelViewSet):

    # explication queryset : 
    # queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [IsProjectContributorOrAuthor]

    # surcharge de get_queryset car on veut filtrer les comments en fonction de l'utilisateur
    def get_queryset(self):
        """Filtre : seuls les comments des projets accessibles"""
        user = self.request.user
        if not user.is_authenticated:
            return Comment.objects.none()
        return Comment.objects.filter(
            models.Q(issue__project__author=user) | models.Q(issue__project__contributors_project=user)
        ).distinct()

    def perform_create(self, serializer):
        # récupère l'issue depuis les données validées
        issue = serializer.validated_data.get('issue')
        
        # calcule issue_url et UID
        issue_url = f"/api/issues/{issue.id}/"
        # pour UID on ne connaît pas encore l'id du comment, on le laisse vide pour l'instant
        uid_partial = f"Projet n°{issue.project.id} - Issue n°{issue.id} - Comment n°"
        
        # sauvegarde avec author, issue_url, et UID partiel
        comment = serializer.save(
            author=self.request.user,
            issue_url=issue_url,
            UID=uid_partial  # sera complété après save
        )
        
        # met à jour l'UID avec l'id du comment
        comment.UID = f"{uid_partial}{comment.id}"
        comment.save(update_fields=['UID'])
