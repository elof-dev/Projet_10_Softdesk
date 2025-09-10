"""Modèles métier de l'app SoftDesk (Project, Issue, Comment)"""
from django.db import models
from users.models import User
from django.core.exceptions import ValidationError

class Project(models.Model):

    class Type(models.TextChoices):
        BACK_END = 'back-end', 'Back-end'
        FRONT_END = 'front-end', 'Front-end'
        IOS = 'iOS', 'iOS'
        ANDROID = 'Android', 'Android'

    name = models.CharField(max_length=100)
    description = models.TextField()
    type = models.CharField(max_length=20, choices=Type.choices)
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projects_author')
    contributors_project = models.ManyToManyField(User, related_name='projects_contributors_project', blank=True)
    created_time = models.DateTimeField(auto_now_add=True)
    is_deleted = models.BooleanField(default=False)

    def has_contributor(self, user):
        """Renvoie True si `user` est contributeur de ce projet."""
        return self.contributors_project.filter(pk=user.pk).exists()

    def __str__(self):
        return self.name

class Issue(models.Model):
    class Status(models.TextChoices):
        TO_DO = 'à faire', 'À faire'
        IN_PROGRESS = 'en cours', 'En cours'
        DONE = 'terminé', 'Terminé'

    class Priority(models.TextChoices):
        LOW = 'faible', 'Faible'
        MEDIUM = 'moyenne', 'Moyenne'
        HIGH = 'élevée', 'Élevée'

    class Tag(models.TextChoices):
        BUG = 'bug', 'Bug'
        TASK = 'tâche', 'Tâche'
        IMPROVEMENT = 'amélioration', 'Amélioration'

    title = models.CharField(max_length=100)
    description = models.TextField()
    tag = models.CharField(max_length=20, choices=Tag.choices)
    priority = models.CharField(max_length=20, choices=Priority.choices)
    status = models.CharField(max_length=20, choices=Status.choices)
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='issues')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='issues_creator')
    assignee = models.ForeignKey(User, blank=True, null=True, related_name='assigned_issues', on_delete=models.SET_NULL)
    created_time = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.project})"
    
    def clean(self):
        # validation utilisée par les forms/serializers
        if self.assignee and not self.project.contributors_project.filter(pk=self.assignee.pk).exists():
            raise ValidationError({'assignee': "L'utilisateur doit être contributeur du projet."})

    def save(self, *args, **kwargs):
        # applique la validation avant sauvegarde pour éviter les incohérences
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.project})"

class Comment(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments_author')
    description = models.TextField()
    issue = models.ForeignKey(Issue, on_delete=models.CASCADE, related_name='comments')
    created_time = models.DateTimeField(auto_now_add=True)
    issue_url = models.CharField(max_length=100, blank=True)
    UID = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f"Comment by {self.author} on {self.issue}"