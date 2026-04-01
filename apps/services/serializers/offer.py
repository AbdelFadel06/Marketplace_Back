from rest_framework import serializers

from apps.users.serializers import ProviderPublicSerializer
from apps.services.models import ServiceCategory, ServiceOffer
from .category import ServiceCategorySerializer


class ServiceOfferListSerializer(serializers.ModelSerializer):
    """Serializer léger pour les listes (recherche, catalogue)."""
    category_name = serializers.CharField(source='category.name', read_only=True)
    provider_name = serializers.CharField(source='provider.full_name', read_only=True)
    avg_rating = serializers.DecimalField(
        source='provider.provider_profile.avg_rating',
        max_digits=3, decimal_places=2, read_only=True
    )
    total_reviews = serializers.IntegerField(
        source='provider.provider_profile.total_reviews', read_only=True
    )

    class Meta:
        model = ServiceOffer
        fields = [
            'id', 'title', 'price', 'price_type',
            'coverage_city', 'is_available',
            'category_name', 'provider_name', 'avg_rating', 'total_reviews',
        ]


class ServiceOfferDetailSerializer(serializers.ModelSerializer):
    """Serializer complet pour la fiche d'une offre."""
    category = ServiceCategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=ServiceCategory.objects.filter(is_active=True),
        source='category', write_only=True
    )
    provider = ProviderPublicSerializer(read_only=True)

    class Meta:
        model = ServiceOffer
        fields = [
            'id', 'title', 'description',
            'price', 'price_type',
            'coverage_city', 'coverage_zone_detail',
            'availability', 'is_available',
            'category', 'category_id',
            'provider',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['provider', 'created_at', 'updated_at']

    def create(self, validated_data):
        validated_data['provider'] = self.context['request'].user
        return super().create(validated_data)
