from django.conf import settings
from django.db import models


class Message(models.Model):
    booking = models.ForeignKey(
        'bookings.Booking',
        on_delete=models.CASCADE,
        related_name='messages',
        help_text="Les messages sont toujours liés à une réservation",
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_messages',
    )
    content = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Message'
        verbose_name_plural = 'Messages'
        ordering = ['created_at']

    def __str__(self):
        return f"Message de {self.sender.full_name} [booking #{self.booking_id}]"

    @property
    def receiver(self):
        """Retourne le destinataire (l'autre partie de la réservation)."""
        booking = self.booking
        if self.sender_id == booking.client_id:
            return booking.offer.provider
        return booking.client
