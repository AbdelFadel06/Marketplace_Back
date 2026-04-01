from rest_framework import generics

from apps.users.permissions import IsAdminUser
from apps.bookings.models import Booking
from apps.bookings.serializers import BookingSerializer


class AdminBookingListView(generics.ListAPIView):
    """[Admin] Toutes les réservations de la plateforme."""
    serializer_class = BookingSerializer
    permission_classes = [IsAdminUser]
    queryset = Booking.objects.all().select_related(
        'client', 'offer__provider', 'offer__category'
    )
