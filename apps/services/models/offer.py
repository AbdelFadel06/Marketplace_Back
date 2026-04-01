from django.db import models

from .category import ServiceCategory


class ServiceOffer(models.Model):
    class PriceType(models.TextChoices):
        FIXED = 'fixed', 'Forfait fixe'
        HOURLY = 'hourly', 'Tarif horaire'
        NEGOTIABLE = 'negotiable', 'Sur devis'

    provider = models.ForeignKey(
        'users.CustomUser',
        on_delete=models.CASCADE,
        related_name='offers',
        limit_choices_to={'role': 'provider'},
    )
    category = models.ForeignKey(
        ServiceCategory,
        on_delete=models.PROTECT,
        related_name='offers',
    )

    title = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    price_type = models.CharField(
        max_length=12, choices=PriceType.choices, default=PriceType.FIXED
    )

    # Zone de couverture géographique (ville / quartier pour l'instant)
    coverage_city = models.CharField(max_length=100)
    coverage_zone_detail = models.CharField(
        max_length=255, blank=True,
        help_text="Quartiers ou zones spécifiques couverts"
    )

    # Disponibilités (JSON : {"lundi": ["08:00-12:00", "14:00-18:00"], ...})
    availability = models.JSONField(
        default=dict, blank=True,
        help_text="Plages horaires par jour de la semaine"
    )

    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Offre de service"
        verbose_name_plural = "Offres de services"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} — {self.provider.full_name} ({self.category.name})"
