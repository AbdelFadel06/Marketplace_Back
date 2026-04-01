from django.conf import settings
from django.db import models


class Transaction(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'En attente'
        APPROVED = 'approved', 'Approuvé'
        DECLINED = 'declined', 'Refusé'
        CANCELLED = 'cancelled', 'Annulé'
        REFUNDED = 'refunded', 'Remboursé'

    class TransactionType(models.TextChoices):
        PAYMENT = 'payment', 'Paiement client'
        PAYOUT = 'payout', 'Reversement prestataire'
        REFUND = 'refund', 'Remboursement'

    booking = models.ForeignKey(
        'bookings.Booking',
        on_delete=models.PROTECT,
        related_name='transactions',
    )
    initiated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='transactions',
    )
    transaction_type = models.CharField(
        max_length=10, choices=TransactionType.choices
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=5, default='XOF')
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.PENDING
    )

    # Référence FedaPay
    fedapay_transaction_id = models.CharField(max_length=100, blank=True)
    fedapay_reference = models.CharField(max_length=100, blank=True)
    payment_method = models.CharField(
        max_length=50, blank=True,
        help_text="MTN Mobile Money, Moov Money, etc."
    )
    phone_number = models.CharField(
        max_length=20, blank=True,
        help_text="Numéro Mobile Money utilisé"
    )

    # Métadonnées webhook
    raw_webhook_data = models.JSONField(default=dict, blank=True)
    failure_reason = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Transaction'
        verbose_name_plural = 'Transactions'
        ordering = ['-created_at']

    def __str__(self):
        return (
            f"Transaction #{self.pk} — {self.get_transaction_type_display()} "
            f"{self.amount} {self.currency} [{self.status}]"
        )
