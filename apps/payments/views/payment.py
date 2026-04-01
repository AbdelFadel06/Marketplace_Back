import json

from django.conf import settings
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.bookings.models import Booking
from apps.users.permissions import IsAdminUser, IsClient
from apps.payments.models import Transaction
from apps.payments.serializers import InitiatePaymentSerializer, TransactionSerializer
from apps.payments import fedapay_service


class InitiatePaymentView(APIView):
    """
    [Client] Initier un paiement Mobile Money via FedaPay après la prestation.

    Le paiement est déclenché une fois la prestation terminée (statut = completed).
    Retourne une URL de paiement vers laquelle rediriger le client.
    """
    permission_classes = [IsClient]

    @swagger_auto_schema(
        operation_summary="[Client] Payer une prestation terminée",
        request_body=InitiatePaymentSerializer,
        responses={
            200: openapi.Response(
                'URL de paiement générée',
                openapi.Schema(type=openapi.TYPE_OBJECT, properties={
                    'payment_url': openapi.Schema(type=openapi.TYPE_STRING),
                    'transaction_id': openapi.Schema(type=openapi.TYPE_INTEGER),
                })
            )
        }
    )
    def post(self, request):
        serializer = InitiatePaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        booking_id = serializer.validated_data['booking_id']
        phone_number = serializer.validated_data['phone_number']
        payment_method = serializer.validated_data['payment_method']

        try:
            booking = Booking.objects.get(pk=booking_id, client=request.user)
        except Booking.DoesNotExist:
            return Response({'detail': 'Réservation introuvable.'}, status=status.HTTP_404_NOT_FOUND)

        # Le paiement n'est possible qu'après la fin de la prestation
        if booking.status != Booking.Status.COMPLETED:
            return Response(
                {'detail': 'Le paiement est disponible uniquement après la fin de la prestation.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Vérifier qu'il n'y a pas déjà un paiement approuvé
        if Transaction.objects.filter(
            booking=booking,
            transaction_type=Transaction.TransactionType.PAYMENT,
            status=Transaction.Status.APPROVED,
        ).exists():
            return Response(
                {'detail': 'Cette prestation a déjà été payée.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Créer la transaction en attente
        transaction = Transaction.objects.create(
            booking=booking,
            initiated_by=request.user,
            transaction_type=Transaction.TransactionType.PAYMENT,
            amount=booking.total_amount,
            payment_method=payment_method,
            phone_number=phone_number,
        )

        try:
            result = fedapay_service.create_transaction(booking, phone_number, payment_method)
            transaction.fedapay_transaction_id = result['fedapay_id']
            transaction.fedapay_reference = result['reference']
            transaction.save(update_fields=['fedapay_transaction_id', 'fedapay_reference'])

            return Response({
                'payment_url': result['payment_url'],
                'transaction_id': transaction.pk,
            })
        except Exception as exc:
            transaction.status = Transaction.Status.DECLINED
            transaction.failure_reason = str(exc)
            transaction.save(update_fields=['status', 'failure_reason'])
            return Response(
                {'detail': 'Erreur lors de la création du paiement FedaPay.', 'error': str(exc)},
                status=status.HTTP_502_BAD_GATEWAY,
            )


class FedaPayWebhookView(APIView):
    """
    Webhook FedaPay — reçoit les notifications de paiement.
    Endpoint public, protégé par vérification de signature HMAC.
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    @swagger_auto_schema(auto_schema=None)
    def post(self, request):
        payload = request.body
        signature = request.headers.get('X-Fedapay-Signature', '')

        if settings.FEDAPAY_WEBHOOK_SECRET and not fedapay_service.verify_webhook_signature(payload, signature):
            return Response({'detail': 'Signature invalide.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            data = json.loads(payload)
        except json.JSONDecodeError:
            return Response({'detail': 'Payload invalide.'}, status=status.HTTP_400_BAD_REQUEST)

        fedapay_id = str(data.get('id', ''))
        new_status = data.get('status', '')

        try:
            transaction = Transaction.objects.get(fedapay_transaction_id=fedapay_id)
        except Transaction.DoesNotExist:
            return Response({'detail': 'Transaction inconnue.'}, status=status.HTTP_404_NOT_FOUND)

        status_map = {
            'approved': Transaction.Status.APPROVED,
            'declined': Transaction.Status.DECLINED,
            'cancelled': Transaction.Status.CANCELLED,
            'refunded': Transaction.Status.REFUNDED,
        }
        if new_status in status_map:
            transaction.status = status_map[new_status]
            transaction.raw_webhook_data = data
            transaction.save(update_fields=['status', 'raw_webhook_data'])

        return Response({'detail': 'OK'})


class MyTransactionsView(generics.ListAPIView):
    """[Client] Historique de ses paiements."""
    serializer_class = TransactionSerializer
    permission_classes = [IsClient]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Transaction.objects.none()
        return Transaction.objects.filter(
            initiated_by=self.request.user
        ).select_related('booking')


class AdminTransactionListView(generics.ListAPIView):
    """[Admin] Toutes les transactions de la plateforme."""
    serializer_class = TransactionSerializer
    permission_classes = [IsAdminUser]
    queryset = Transaction.objects.all().select_related('booking', 'initiated_by')
