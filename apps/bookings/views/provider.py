from django.utils import timezone
from drf_yasg.utils import swagger_auto_schema
from rest_framework import generics
from rest_framework.response import Response

from apps.users.permissions import IsProvider
from apps.bookings.models import Booking
from apps.bookings.serializers import BookingSerializer, BookingStatusUpdateSerializer


class ProviderBookingListView(generics.ListAPIView):
    """[Prestataire] Lister les réservations sur ses offres."""
    serializer_class = BookingSerializer
    permission_classes = [IsProvider]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Booking.objects.none()
        return Booking.objects.filter(
            offer__provider=self.request.user
        ).select_related('client', 'offer__category')


class ProviderBookingStatusView(generics.UpdateAPIView):
    """[Prestataire] Accepter, refuser, démarrer ou terminer une réservation."""
    serializer_class = BookingStatusUpdateSerializer
    permission_classes = [IsProvider]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Booking.objects.none()
        return Booking.objects.filter(offer__provider=self.request.user)

    @swagger_auto_schema(
        operation_summary="[Prestataire] Changer le statut d'une réservation",
        request_body=BookingStatusUpdateSerializer
    )
    def patch(self, request, *args, **kwargs):
        booking = self.get_object()
        serializer = BookingStatusUpdateSerializer(
            booking, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        new_status = serializer.validated_data.get('status')
        if new_status == Booking.Status.COMPLETED:
            serializer.validated_data['completed_at'] = timezone.now()
            profile = booking.offer.provider.provider_profile
            profile.total_completed_bookings += 1
            profile.save(update_fields=['total_completed_bookings'])
        serializer.save()
        return Response(BookingSerializer(booking).data)
