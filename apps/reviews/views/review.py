from drf_yasg.utils import swagger_auto_schema
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.users.permissions import IsClient, IsProvider
from apps.reviews.models import Review, ReviewReply
from apps.reviews.serializers import (
    ReviewReplyCreateSerializer,
    ReviewReplySerializer,
    ReviewSerializer,
)


class ReviewCreateView(generics.CreateAPIView):
    """[Client] Soumettre un avis après une prestation terminée."""
    serializer_class = ReviewSerializer
    permission_classes = [IsClient]

    @swagger_auto_schema(
        operation_summary="[Client] Laisser un avis",
        request_body=ReviewSerializer,
        responses={201: ReviewSerializer},
    )
    def post(self, request, *args, **kwargs):
        serializer = ReviewSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        review = serializer.save()
        return Response(ReviewSerializer(review).data, status=status.HTTP_201_CREATED)


class ProviderReviewListView(generics.ListAPIView):
    """Liste publique des avis d'un prestataire."""
    serializer_class = ReviewSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Review.objects.none()
        return Review.objects.filter(
            provider_id=self.kwargs['provider_id']
        ).select_related('client', 'reply').order_by('-created_at')


class ReviewReplyView(generics.CreateAPIView):
    """[Prestataire] Répondre à un avis reçu (une seule réponse possible)."""
    serializer_class = ReviewReplyCreateSerializer
    permission_classes = [IsProvider]

    def get_review(self):
        return Review.objects.get(
            pk=self.kwargs['review_id'],
            provider=self.request.user,
        )

    @swagger_auto_schema(
        operation_summary="[Prestataire] Répondre à un avis",
        request_body=ReviewReplyCreateSerializer,
        responses={201: ReviewReplySerializer},
    )
    def post(self, request, *args, **kwargs):
        review = self.get_review()
        if hasattr(review, 'reply'):
            return Response(
                {"detail": "Vous avez déjà répondu à cet avis."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = ReviewReplyCreateSerializer(
            data=request.data,
            context={'request': request, 'review': review},
        )
        serializer.is_valid(raise_exception=True)
        reply = serializer.save()
        return Response(ReviewReplySerializer(reply).data, status=status.HTTP_201_CREATED)


class MyReviewsView(generics.ListAPIView):
    """[Client] Tous les avis laissés par l'utilisateur connecté."""
    serializer_class = ReviewSerializer
    permission_classes = [IsClient]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Review.objects.none()
        return Review.objects.filter(
            client=self.request.user
        ).select_related('provider', 'reply').order_by('-created_at')
