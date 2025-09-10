from rest_framework import serializers
from .models import User
from datetime import date

class UserSerializer(serializers.ModelSerializer):
    """
    - password: write-only (hashé via create_user)
    - birth_date: validation de l'âge >= 15 ans
    """
    #rend le champs oblogatoire ici pour le laisser vide dans le model poru créer le superuser sans birthdate
    birth_date = serializers.DateField(required=True)

    class Meta:
        model = User
        fields = [
            'id', 'username', 'password', 'email', 'birth_date',
            'can_be_contacted', 'can_data_be_shared', 'first_name', 'last_name', 'date_joined'
        ]
        #à la création d'un user, 'date_joined' est automatiquement défini et non remplissable
        #pas besoin de rajouter read_only_fields sur 'id' car c'est un champ auto-généré et non modifiable
        read_only_fields = ['date_joined']


    def validate_birth_date(self, value):
        """Vérifie que l'utilisateur a au moins 15 ans."""  
        today = date.today()
        age = today.year - value.year - ((today.month, today.day) < (value.month, value.day))
        if age < 15:
            raise serializers.ValidationError("Vous devez avoir au moins 15 ans pour vous inscrire.")
        return value

    def create(self, validated_data):
        """Crée l'utilisateur en hashant le mot de passe (create_user).Create laisserait le mdp en clair"""
        user = User.objects.create_user(**validated_data)
        return user
    
    