from drf_yasg.utils import swagger_auto_schema
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.bookings.models import Booking
from apps.messaging.models import Message
from apps.messaging.serializers import MessageCreateSerializer, MessageSerializer


def get_booking_for_user(booking_id, user):
    """Retourne la réservation si l'utilisateur est client ou prestataire."""
    return Booking.objects.get(
        pk=booking_id,
        **{'client': user} if user.role == 'client' else {'offer__provider': user},
    )


class BookingMessageView(generics.ListCreateAPIView):
    """Lister et envoyer des messages pour une réservation."""
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return MessageCreateSerializer
        return MessageSerializer

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Message.objects.none()
        booking = get_booking_for_user(self.kwargs['booking_id'], self.request.user)
        Message.objects.filter(
            booking=booking, is_read=False
        ).exclude(sender=self.request.user).update(is_read=True)
        return Message.objects.filter(booking=booking).select_related('sender')

    def create(self, request, *args, **kwargs):
        booking = get_booking_for_user(self.kwargs['booking_id'], request.user)
        if booking.status in ('completed', 'cancelled', 'rejected'):
            return Response(
                {"detail": "Impossible d'envoyer un message sur une réservation clôturée."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = MessageCreateSerializer(
            data=request.data,
            context={'request': request, 'booking': booking},
        )
        serializer.is_valid(raise_exception=True)
        message = serializer.save()
        return Response(
            MessageSerializer(message, context={'request': request}).data,
            status=status.HTTP_201_CREATED,
        )


class ConversationListView(APIView):
    """Liste des conversations (réservations avec messages) pour l'utilisateur connecté."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        if user.role == 'client':
            bookings = Booking.objects.filter(client=user)
        else:
            bookings = Booking.objects.filter(offer__provider=user)

        bookings = (
            bookings
            .filter(messages__isnull=False)
            .distinct()
            .select_related('offer', 'offer__provider', 'client')
            .prefetch_related('messages')
        )

        data = []
        for booking in bookings:
            msgs = list(booking.messages.all())
            last_msg = msgs[-1] if msgs else None
            unread = sum(1 for m in msgs if not m.is_read and m.sender_id != user.id)

            other_name = (
                booking.offer.provider.full_name
                if user.role == 'client'
                else booking.client.full_name
            )

            data.append({
                'booking_id': booking.id,
                'offer_title': booking.offer.title,
                'other_name': other_name,
                'status': booking.status,
                'last_message': {
                    'content': last_msg.content,
                    'is_mine': last_msg.sender_id == user.id,
                    'created_at': last_msg.created_at.isoformat(),
                } if last_msg else None,
                'unread_count': unread,
            })

        data.sort(
            key=lambda x: x['last_message']['created_at'] if x['last_message'] else '',
            reverse=True,
        )
        return Response(data)


class UnreadCountView(generics.GenericAPIView):
    """Nombre de messages non lus pour l'utilisateur connecté."""
    permission_classes = [IsAuthenticated]
    serializer_class = MessageSerializer

    @swagger_auto_schema(operation_summary="Nombre de messages non lus")
    def get(self, request):
        user = request.user
        if user.role == 'client':
            bookings = Booking.objects.filter(client=user)
        else:
            bookings = Booking.objects.filter(offer__provider=user)

        count = Message.objects.filter(
            booking__in=bookings,
            is_read=False,
        ).exclude(sender=user).count()
        return Response({'unread_count': count})
