from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from apps.users.models import ClientProfile, CustomUser, ProviderProfile
from .profiles import ClientProfileSerializer, ProviderProfileSerializer, UserDetailSerializer


class ClientRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, label="Confirmer le mot de passe")
    profile = ClientProfileSerializer(required=False)

    class Meta:
        model = CustomUser
        fields = ['email', 'phone', 'first_name', 'last_name', 'password', 'password2', 'profile']

    def validate(self, attrs):
        if attrs['password'] != attrs.pop('password2'):
            raise serializers.ValidationError({"password": "Les mots de passe ne correspondent pas."})
        return attrs

    def create(self, validated_data):
        profile_data = validated_data.pop('profile', {})
        user = CustomUser.objects.create_user(
            role=CustomUser.Role.CLIENT, **validated_data
        )
        ClientProfile.objects.create(user=user, **profile_data)
        return user


class ProviderRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, label="Confirmer le mot de passe")
    profile = ProviderProfileSerializer(required=False)

    class Meta:
        model = CustomUser
        fields = ['email', 'phone', 'first_name', 'last_name', 'password', 'password2', 'profile']

    def validate(self, attrs):
        if attrs['password'] != attrs.pop('password2'):
            raise serializers.ValidationError({"password": "Les mots de passe ne correspondent pas."})
        return attrs

    def create(self, validated_data):
        profile_data = validated_data.pop('profile', {})
        user = CustomUser.objects.create_user(
            role=CustomUser.Role.PROVIDER, **validated_data
        )
        ProviderProfile.objects.create(user=user, **profile_data)
        return user
