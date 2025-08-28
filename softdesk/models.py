"""Modèles métier de l'app SoftDesk (Project, Issue, Comment)"""
from django.db import models
from users.models import User
from django.conf import settings



class Project(models.Model):

    class Type(models.TextChoices):
        BACK_END = 'back-end', 'Back-end'
        FRONT_END = 'front-end', 'Front-end'
        IOS = 'iOS', 'iOS'
        ANDROID = 'Android', 'Android'

    name = models.CharField(max_length=128)
    description = models.TextField()
    type = models.CharField(max_length=20, choices=Type.choices)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='projects_authored')
    contributors = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='projects_contributed')
    created_time = models.DateTimeField(auto_now_add=True)
    is_deleted = models.BooleanField(default=False)

    def __str__(self):
        return self.name

class Contributor(models.Model):

    user_id = models.ForeignKey(User, on_delete=models.CASCADE)
    project_id = models.ForeignKey(Project, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('project_id', 'user_id')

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
    title = models.CharField(max_length=128)
    description = models.TextField()
    tag = models.CharField(max_length=20, choices=Tag.choices)
    priority = models.CharField(max_length=10, choices=Priority.choices)
    status = models.CharField(max_length=10, choices=Status.choices)
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='issues')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='issues_created')
    assignee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='issues_assigned')
    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

class Comment(models.Model):
    issue = models.ForeignKey(Issue, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    description = models.TextField()
    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Comment by {self.author} on {self.issue}"