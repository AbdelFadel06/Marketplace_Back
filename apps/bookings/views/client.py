from drf_yasg.utils import swagger_auto_schema
from rest_framework import generics, status
from rest_framework.response import Response

from apps.users.permissions import IsClient
from apps.bookings.models import Booking
from apps.bookings.serializers import (
    BookingCreateSerializer,
    BookingSerializer,
    BookingStatusUpdateSerializer,
    BookingUpdateSerializer,
)


class ClientBookingListCreateView(generics.ListCreateAPIView):
    """[Client] Lister l'historique et créer une nouvelle réservation."""
    permission_classes = [IsClient]

    def get_serializer_class(self):
        if getattr(self, 'swagger_fake_view', False) or (self.request and self.request.method == 'POST'):
            return BookingCreateSerializer
        return BookingSerializer

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Booking.objects.none()
        return Booking.objects.filter(
            client=self.request.user
        ).select_related('offer__provider__provider_profile', 'offer__category')

    @swagger_auto_schema(operation_summary="[Client] Créer une réservation")
    def post(self, request, *args, **kwargs):
        serializer = BookingCreateSerializer(
            data=request.data, context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        booking = serializer.save()
        return Response(BookingSerializer(booking).data, status=status.HTTP_201_CREATED)


class ClientBookingDetailView(generics.RetrieveAPIView):
    """[Client] Détail d'une réservation."""
    serializer_class = BookingSerializer
    permission_classes = [IsClient]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Booking.objects.none()
        return Booking.objects.filter(client=self.request.user)


class ClientBookingUpdateView(generics.UpdateAPIView):
    """[Client] Modifier les détails d'une réservation (date, adresse, notes).
    Disponible uniquement si statut = requested ou accepted."""
    serializer_class = BookingUpdateSerializer
    permission_classes = [IsClient]
    http_method_names = ['patch']

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Booking.objects.none()
        return Booking.objects.filter(
            client=self.request.user,
            status__in=[Booking.Status.REQUESTED, Booking.Status.ACCEPTED],
        )

    @swagger_auto_schema(operation_summary="[Client] Modifier une réservation")
    def patch(self, request, *args, **kwargs):
        booking = self.get_object()
        serializer = BookingUpdateSerializer(booking, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(BookingSerializer(booking).data)


class ClientBookingCancelView(generics.UpdateAPIView):
    """[Client] Annuler une réservation (uniquement si requested ou accepted)."""
    serializer_class = BookingStatusUpdateSerializer
    permission_classes = [IsClient]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Booking.objects.none()
        return Booking.objects.filter(
            client=self.request.user,
            status__in=[Booking.Status.REQUESTED, Booking.Status.ACCEPTED]
        )

    def patch(self, request, *args, **kwargs):
        booking = self.get_object()
        serializer = BookingStatusUpdateSerializer(
            booking, data={'status': 'cancelled', **request.data}, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(BookingSerializer(booking).data)
