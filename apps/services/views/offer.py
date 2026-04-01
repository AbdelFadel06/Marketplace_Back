from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import AllowAny

from apps.users.permissions import IsVerifiedProvider
from apps.services.models import ServiceOffer
from apps.services.serializers import ServiceOfferDetailSerializer, ServiceOfferListSerializer


class ServiceOfferListView(generics.ListAPIView):
    """Catalogue public des offres (filtrable, recherchable)."""
    serializer_class = ServiceOfferListSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'coverage_city', 'price_type', 'is_available']
    search_fields = ['title', 'description', 'coverage_city']
    ordering_fields = ['price', 'created_at', 'provider__provider_profile__avg_rating']
    ordering = ['-created_at']

    def get_queryset(self):
        return ServiceOffer.objects.filter(
            is_available=True,
            provider__provider_profile__verification_status='verified',
        ).select_related('provider__provider_profile', 'category')


class ServiceOfferDetailView(generics.RetrieveAPIView):
    """Fiche complète d'une offre."""
    serializer_class = ServiceOfferDetailSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return ServiceOffer.objects.filter(
            is_available=True,
            provider__provider_profile__verification_status='verified',
        ).select_related('provider__provider_profile', 'category')


class ProviderOfferListCreateView(generics.ListCreateAPIView):
    """[Prestataire] Lister et créer ses propres offres."""
    permission_classes = [IsVerifiedProvider]

    def get_serializer_class(self):
        if self.request and self.request.method == 'POST':
            return ServiceOfferDetailSerializer
        return ServiceOfferListSerializer

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return ServiceOffer.objects.none()
        return ServiceOffer.objects.filter(
            provider=self.request.user
        ).select_related('category')


class ProviderOfferDetailView(generics.RetrieveUpdateDestroyAPIView):
    """[Prestataire] Voir, modifier ou supprimer une de ses offres."""
    serializer_class = ServiceOfferDetailSerializer
    permission_classes = [IsVerifiedProvider]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return ServiceOffer.objects.none()
        return ServiceOffer.objects.filter(provider=self.request.user)
