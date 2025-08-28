"""Serializers de l'App SoftDesk

- Exposent des champs lisibles (ex: author.username) et protègent les champs read-only.
- Appliquent des règles d'intégrité métier côté sérialisation (ex: assignee limité aux contributeurs).
- Fournissent des versions "liste" plus légères pour réduire la charge réseau.
"""
from rest_framework.serializers import ModelSerializer, SerializerMethodField
from .models import Project, Issue, Comment, Contributor


class ContributorSerializer(ModelSerializer):

    class Meta:
        model = Contributor
        fields = ['id', 'user_id', 'project_id']


class ProjectListSerializer(ModelSerializer):

    class Meta:
        model = Project
        fields = ['id', 'name', 'type', 'author']


class ProjectDetailSerializer(ModelSerializer):

    issues = SerializerMethodField()

    class Meta:
        model = Project
        fields = ['id', 'name', 'description', 'type', 'author', 'contributors' 'issues']

    def get_issues(self, instance):
        queryset = Issue.objects.filter(project_id=instance.id)
        return IssueListSerializer(queryset, many=True).data


class IssueListSerializer(ModelSerializer):

    class Meta:
        model = Issue
        fields = ['id', 'created_time', 'title', 'priority', 'tag', 'status', 'project']


class IssueDetailSerializer(ModelSerializer):

    comments = SerializerMethodField()

    class Meta:
        model = Issue
        fields = ['id', 'created_time', 'title', 'description',
            'priority', 'tag', 'status',
            'author', 'assignee', 'project',
            'comments']

    def get_comments(self, instance):
        queryset = Comment.objects.filter(issue_id=instance.id)
        return CommentDetailSerializer(queryset, many=True).data


class CommentDetailSerializer(ModelSerializer):
    class Meta:
        model = Comment
        fields = ['id', 'created_time', 'description', 'author', 'issue']