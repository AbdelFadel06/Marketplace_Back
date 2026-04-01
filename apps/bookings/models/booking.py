from decimal import Decimal

from django.conf import settings
from django.db import models


class Booking(models.Model):
    class Status(models.TextChoices):
        REQUESTED = 'requested', 'Demandée'
        ACCEPTED = 'accepted', 'Acceptée'
        REJECTED = 'rejected', 'Refusée'
        IN_PROGRESS = 'in_progress', 'En cours'
        COMPLETED = 'completed', 'Terminée'
        CANCELLED = 'cancelled', 'Annulée'

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='bookings_as_client',
        limit_choices_to={'role': 'client'},
    )
    offer = models.ForeignKey(
        'services.ServiceOffer',
        on_delete=models.PROTECT,
        related_name='bookings',
    )
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.REQUESTED
    )

    # Détails de la prestation
    scheduled_at = models.DateTimeField(help_text="Date et heure souhaitées")
    address = models.CharField(max_length=255, help_text="Adresse d'intervention")
    city = models.CharField(max_length=100)
    notes = models.TextField(blank=True, help_text="Instructions ou précisions du client")

    # Finances
    total_amount = models.DecimalField(
        max_digits=10, decimal_places=2,
        help_text="Montant total payé par le client"
    )
    platform_fee = models.DecimalField(
        max_digits=10, decimal_places=2, default=0,
        help_text="Commission plateforme (10%)"
    )
    provider_payout = models.DecimalField(
        max_digits=10, decimal_places=2, default=0,
        help_text="Montant reversé au prestataire (90%)"
    )

    # Raison d'annulation ou refus
    cancellation_reason = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Réservation'
        verbose_name_plural = 'Réservations'
        ordering = ['-created_at']

    def __str__(self):
        return (
            f"Réservation #{self.pk} — {self.client.full_name} "
            f"→ {self.offer.provider.full_name} [{self.status}]"
        )

    def save(self, *args, **kwargs):
        if self.total_amount is not None:
            rate = Decimal(str(getattr(settings, 'PLATFORM_COMMISSION_RATE', 0.10)))
            self.platform_fee = round(self.total_amount * rate, 2)
            self.provider_payout = round(self.total_amount - self.platform_fee, 2)
        super().save(*args, **kwargs)
