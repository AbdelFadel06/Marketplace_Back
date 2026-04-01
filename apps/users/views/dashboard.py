from django.db.models import Count, Q, Sum
from drf_yasg.utils import swagger_auto_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.bookings.models import Booking
from apps.payments.models import Transaction
from apps.reviews.models import Review
from apps.services.models import ServiceCategory, ServiceOffer
from apps.services.serializers import ServiceCategorySerializer, ServiceOfferListSerializer
from apps.users.permissions import IsAdminUser, IsClient, IsProvider


class ClientDashboardView(APIView):
    """[Client] Tableau de bord — statistiques et activité récente."""
    permission_classes = [IsClient]

    @swagger_auto_schema(operation_summary="[Client] Tableau de bord")
    def get(self, request):
        user = request.user
        bookings_qs = Booking.objects.filter(client=user)

        stats = bookings_qs.aggregate(
            total=Count('id'),
            pending=Count('id', filter=Q(status__in=['requested', 'accepted'])),
            in_progress=Count('id', filter=Q(status='in_progress')),
            completed=Count('id', filter=Q(status='completed')),
            cancelled=Count('id', filter=Q(status='cancelled')),
            total_spent=Sum('total_amount', filter=Q(status='completed')),
        )

        recent_bookings = bookings_qs.select_related(
            'offer__category', 'offer__provider'
        ).order_by('-created_at')[:5].values(
            'id', 'status', 'scheduled_at',
            'offer__title', 'offer__provider__first_name',
            'offer__provider__last_name', 'total_amount',
        )

        reviews_count = Review.objects.filter(client=user).count()

        # Catégories actives
        categories = ServiceCategory.objects.filter(is_active=True)
        categories_data = ServiceCategorySerializer(categories, many=True).data

        # Offres issues des réservations récentes du client (dédupliquées)
        recent_offer_ids = list(
            bookings_qs.filter(offer__isnull=False)
            .order_by('-created_at')
            .values_list('offer_id', flat=True)
            .distinct()[:6]
        )
        recent_offers_qs = ServiceOffer.objects.filter(
            id__in=recent_offer_ids,
            is_available=True,
        ).select_related('provider__provider_profile', 'category')
        # Conserver l'ordre des réservations récentes
        recent_offers_qs = sorted(recent_offers_qs, key=lambda o: recent_offer_ids.index(o.id))
        recent_offers_data = ServiceOfferListSerializer(recent_offers_qs, many=True).data

        # Meilleures offres (prestataires vérifiés, triées par note)
        top_offers_qs = ServiceOffer.objects.filter(
            is_available=True,
            provider__provider_profile__verification_status='verified',
            provider__provider_profile__total_reviews__gt=0,
        ).select_related('provider__provider_profile', 'category').order_by(
            '-provider__provider_profile__avg_rating'
        )[:8]
        top_offers_data = ServiceOfferListSerializer(top_offers_qs, many=True).data

        return Response({
            'stats': {
                'total_bookings': stats['total'],
                'pending': stats['pending'],
                'in_progress': stats['in_progress'],
                'completed': stats['completed'],
                'cancelled': stats['cancelled'],
                'total_spent': stats['total_spent'] or 0,
                'reviews_given': reviews_count,
            },
            'recent_bookings': list(recent_bookings),
            'categories': categories_data,
            'recent_offers': recent_offers_data,
            'top_offers': top_offers_data,
        })


class ProviderDashboardView(APIView):
    """[Prestataire] Tableau de bord — revenus, réservations, note."""
    permission_classes = [IsProvider]

    @swagger_auto_schema(operation_summary="[Prestataire] Tableau de bord")
    def get(self, request):
        user = request.user
        bookings_qs = Booking.objects.filter(offer__provider=user)

        stats = bookings_qs.aggregate(
            total=Count('id'),
            pending=Count('id', filter=Q(status='requested')),
            accepted=Count('id', filter=Q(status='accepted')),
            in_progress=Count('id', filter=Q(status='in_progress')),
            completed=Count('id', filter=Q(status='completed')),
            cancelled=Count('id', filter=Q(status__in=['cancelled', 'rejected'])),
            gross_revenue=Sum('total_amount', filter=Q(status='completed')),
            net_revenue=Sum('provider_payout', filter=Q(status='completed')),
            platform_fees=Sum('platform_fee', filter=Q(status='completed')),
        )

        recent_bookings = bookings_qs.select_related(
            'client', 'offer__category'
        ).order_by('-created_at')[:5].values(
            'id', 'status', 'scheduled_at',
            'client__first_name', 'client__last_name',
            'offer__title', 'total_amount', 'provider_payout',
        )

        profile = getattr(user, 'provider_profile', None)

        return Response({
            'stats': {
                'total_bookings': stats['total'],
                'pending_requests': stats['pending'],
                'accepted': stats['accepted'],
                'in_progress': stats['in_progress'],
                'completed': stats['completed'],
                'cancelled': stats['cancelled'],
                'gross_revenue': stats['gross_revenue'] or 0,
                'net_revenue': stats['net_revenue'] or 0,
                'platform_fees_paid': stats['platform_fees'] or 0,
            },
            'rating': {
                'avg': float(profile.avg_rating) if profile else 0,
                'total_reviews': profile.total_reviews if profile else 0,
            },
            'verification_status': profile.verification_status if profile else None,
            'recent_bookings': list(recent_bookings),
        })


class AdminDashboardView(APIView):
    """[Admin] Tableau de bord plateforme — statistiques globales."""
    permission_classes = [IsAdminUser]

    @swagger_auto_schema(operation_summary="[Admin] Tableau de bord plateforme")
    def get(self, request):
        from apps.users.models import CustomUser, ProviderProfile

        user_stats = CustomUser.objects.aggregate(
            total_clients=Count('id', filter=Q(role='client')),
            total_providers=Count('id', filter=Q(role='provider')),
        )
        provider_stats = ProviderProfile.objects.aggregate(
            pending=Count('id', filter=Q(verification_status='pending')),
            verified=Count('id', filter=Q(verification_status='verified')),
            suspended=Count('id', filter=Q(verification_status='suspended')),
        )
        booking_stats = Booking.objects.aggregate(
            total=Count('id'),
            completed=Count('id', filter=Q(status='completed')),
            in_progress=Count('id', filter=Q(status='in_progress')),
            cancelled=Count('id', filter=Q(status__in=['cancelled', 'rejected'])),
            gross_volume=Sum('total_amount', filter=Q(status='completed')),
            platform_revenue=Sum('platform_fee', filter=Q(status='completed')),
        )
        transaction_stats = Transaction.objects.aggregate(
            total_transactions=Count('id'),
            approved=Count('id', filter=Q(status='approved')),
            declined=Count('id', filter=Q(status='declined')),
        )

        return Response({
            'users': {**user_stats, **provider_stats},
            'bookings': booking_stats,
            'transactions': transaction_stats,
        })
