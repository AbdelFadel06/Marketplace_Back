from rest_framework import serializers

from apps.payments.models import Transaction


class TransactionSerializer(serializers.ModelSerializer):
    transaction_type_display = serializers.CharField(
        source='get_transaction_type_display', read_only=True
    )
    status_display = serializers.CharField(
        source='get_status_display', read_only=True
    )

    class Meta:
        model = Transaction
        fields = [
            'id', 'booking', 'transaction_type', 'transaction_type_display',
            'amount', 'currency', 'status', 'status_display',
            'fedapay_transaction_id', 'fedapay_reference',
            'payment_method', 'phone_number',
            'failure_reason',
            'created_at', 'updated_at',
        ]
        read_only_fields = fields


class InitiatePaymentSerializer(serializers.Serializer):
    """Données pour initier un paiement Mobile Money."""
    booking_id = serializers.IntegerField()
    phone_number = serializers.CharField(
        max_length=20,
        help_text="Numéro Mobile Money (ex: +22961000000)"
    )
    payment_method = serializers.ChoiceField(
        choices=[('mtn', 'MTN Mobile Money'), ('moov', 'Moov Money')],
        default='mtn',
    )
