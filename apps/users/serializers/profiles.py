from rest_framework import serializers

from apps.users.models import ClientProfile, CustomUser, ProviderProfile


class ClientProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClientProfile
        fields = ['avatar', 'address', 'city', 'created_at']
        read_only_fields = ['created_at']


class ProviderProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProviderProfile
        fields = [
            'avatar', 'bio',
            'id_document', 'expertise_proof',
            'verification_status', 'rejection_reason', 'verified_at',
            'avg_rating', 'total_reviews', 'total_completed_bookings',
            'created_at',
        ]
        read_only_fields = [
            'verification_status', 'rejection_reason', 'verified_at',
            'avg_rating', 'total_reviews', 'total_completed_bookings',
            'created_at',
        ]


class UserDetailSerializer(serializers.ModelSerializer):
    client_profile = ClientProfileSerializer(read_only=True)
    provider_profile = ProviderProfileSerializer(read_only=True)

    class Meta:
        model = CustomUser
        fields = [
            'id', 'email', 'phone', 'first_name', 'last_name', 'role',
            'date_joined', 'client_profile', 'provider_profile',
        ]
        read_only_fields = ['id', 'email', 'role', 'date_joined']


class ProviderPublicSerializer(serializers.ModelSerializer):
    """Vue publique d'un prestataire (liste & fiche)."""
    provider_profile = ProviderProfileSerializer(read_only=True)

    class Meta:
        model = CustomUser
        fields = ['id', 'first_name', 'last_name', 'provider_profile']


class ProviderVerificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProviderProfile
        fields = ['verification_status', 'rejection_reason', 'verified_at']
