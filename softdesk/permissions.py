from rest_framework import permissions
from rest_framework.permissions import SAFE_METHODS
from .models import Project, Issue, Comment

#Ces méthodes retournent toujours un booléen car c'est ce qu'attend DRF pour décider

 #classe de permission DRF instanciée par requête via permission_classes dans la vue et appelle ses méthodes
class IsProjectContributorOrAuthor(permissions.BasePermission):
    """
    - POST / GET list/retrieve pour Issue/Comment : autorise si user est contributeur du projet (ou author du projet).
    - PATCH/DELETE (update/destroy) : autorise uniquement si user est author de l'objet (ou is_staff).
    - Pour Project.create : tout utilisateur authentifié peut créer (puis est ajouté en tant que contributeur dans perform_create).
    """
    # Vérifie si l'utilisateur est auteur ou contributeur du projet de cette manière :
    # la méthode prend en paramètre l'utilisateur et le projet qui proviennent de la requête
    # la méthode vérifie si la PK de l'user = project.author_id ou si l'user est dans project.contributors_project
    # et retourne un booléen qui correspond à : True si l'utilisateur est auteur ou contributeur, False sinon
    def _is_contributor_or_author(self, user, project):
        return project.author_id == user.pk or project.contributors_project.filter(pk=user.pk).exists()

    # cette méthode extrait le projet de l'objet qui provient de la requête donc depuis Project Issue Comment (introspection)
    def _get_project_from_obj(self, obj):
        # obj peut être Project, Issue, Comment
        # cas Project
        if isinstance(obj, Project):
            return obj
        # cas Issue (a un attribut project)
        if hasattr(obj, 'project'):
            return obj.project  # Issue has project
        # cas Comment (a un attribut issue qui a un project)
        if hasattr(obj, 'issue'):   # Comment
            return obj.issue.project
        return None
    
    #Méthode qui prend en paramètre la requête (donc avec l'utilisateur, la méthode), la vue et l'objet et retourne un booléen
    def has_permission(self, request, view) -> bool:
        #vérifie que l'utilisateur est authentifié
        if not request.user.is_authenticated:
            return False    
         # anyone authenticated can create a Project
        if getattr(view, 'basename', '') == 'project' and request.method == 'POST':
            return True

        # Create (POST Issue/Comment : vérifier contributeur du projet
        if request.method == 'POST':
            project_id = request.data.get('project')
            if not project_id:
                issue_id = request.data.get('issue')
                if not issue_id:
                    return False
                issue = Issue.objects.get(pk=issue_id)
                project = issue.project
            else:
                project = Project.objects.get(pk=project_id)
            return self._is_contributor_or_author(request.user, project)

        return True # GET, PATCH, DELETE → vérification sur l'objet

    #méthode qui prend en paramètre la requête (donc avec l'utilisateur, la méthode), la vue et l'objet et retourne un booléen
    def has_object_permission(self, request, view, obj):
        project = self._get_project_from_obj(obj)
        if not project:
            return False

        # LIST / RETRIEVE (SAFE_METHODS) : contributor or project author
        if request.method in SAFE_METHODS:
            return self._is_contributor_or_author(request.user, project)

         # PATCH/DELETE : SEULEMENT l'auteur de l'objet
        if request.method in ('PUT', 'PATCH', 'DELETE'):
            return obj.author == request.user

        # default deny
        return False