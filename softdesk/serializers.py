from rest_framework import serializers
from rest_framework.reverse import reverse
from .models import Project, Issue, Comment
from users.models import User

class ProjectSerializer(serializers.ModelSerializer):
    #validation de données, règles métiers
    #permet de spécifier les contributeurs d'un projet en utilisant des clés primaires
    #sans ça je n'ai pas accès à la liste des utilisateurs et je ne peux pas choisir des contributeurs
    contributors_project = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), many=True, required=False)

    class Meta:
        model = Project
        fields = ['id', 'name', 'description', 'type', 'author', 'contributors_project', 'created_time']
        read_only_fields = ['author', 'created_time']

class IssueSerializer(serializers.ModelSerializer):
    assignee = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), allow_null=True, required=False)

    class Meta:
        model = Issue
        fields = '__all__'
        read_only_fields = ['author', 'created_time']

    def validate_assignee(self, value):
        # value = instance User ou None
        if not value:
            return value
        if self.instance:
            project = self.instance.project
        else:
            project_id = self.initial_data.get('project')
            project = Project.objects.get(pk=project_id)
        if not project.contributors_project.filter(pk=value.pk).exists():
            raise serializers.ValidationError("L'utilisateur doit être contributeur du projet.")
        return value

class CommentSerializer(serializers.ModelSerializer):
    issue = serializers.PrimaryKeyRelatedField(queryset=Issue.objects.all())
    
    class Meta:
        model = Comment
        fields = '__all__'
        read_only_fields = ['author', 'created_time', 'UID', 'issue_url']

    def get_issue_url(self, obj):
        """Retourne l'URL de l'issue liée (absolute si request en contexte)."""
        request = self.context.get('request')
        return reverse('issue-detail', kwargs={'pk': obj.issue_id}, request=request)

    def get_uid(self, obj):
        """Chaîne lisible et unique: "<projet> - <issue> - <id commentaire>"."""
        return f"{obj.issue.project.id} - {obj.issue.id} - {obj.id}"
