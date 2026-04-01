from django.db import models

from .user import CustomUser


def provider_document_upload_path(instance, filename):
    return f"providers/{instance.user.id}/documents/{filename}"


def provider_avatar_upload_path(instance, filename):
    return f"providers/{instance.user.id}/avatar/{filename}"


def client_avatar_upload_path(instance, filename):
    return f"clients/{instance.user.id}/avatar/{filename}"


class ProviderProfile(models.Model):
    class VerificationStatus(models.TextChoices):
        PENDING = 'pending', 'En attente'
        VERIFIED = 'verified', 'Vérifié'
        SUSPENDED = 'suspended', 'Suspendu'
        REJECTED = 'rejected', 'Rejeté'

    user = models.OneToOneField(
        CustomUser, on_delete=models.CASCADE, related_name='provider_profile'
    )
    avatar = models.ImageField(upload_to=provider_avatar_upload_path, blank=True, null=True)
    bio = models.TextField(blank=True)

    # Documents de vérification
    id_document = models.FileField(
        upload_to=provider_document_upload_path, blank=True, null=True,
        help_text="Pièce d'identité (CNI, passeport…)"
    )
    expertise_proof = models.FileField(
        upload_to=provider_document_upload_path, blank=True, null=True,
        help_text="Justificatif d'expertise ou de formation"
    )

    verification_status = models.CharField(
        max_length=10,
        choices=VerificationStatus.choices,
        default=VerificationStatus.PENDING,
    )
    rejection_reason = models.TextField(blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)

    # Statistiques calculées
    avg_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    total_reviews = models.PositiveIntegerField(default=0)
    total_completed_bookings = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Profil prestataire'
        verbose_name_plural = 'Profils prestataires'

    def __str__(self):
        return f"Prestataire: {self.user.full_name} [{self.verification_status}]"

    def update_rating(self):
        from apps.reviews.models import Review
        reviews = Review.objects.filter(provider=self.user)
        count = reviews.count()
        if count > 0:
            self.avg_rating = round(
                sum(r.rating for r in reviews) / count, 2
            )
            self.total_reviews = count
            self.save(update_fields=['avg_rating', 'total_reviews'])


class ClientProfile(models.Model):
    user = models.OneToOneField(
        CustomUser, on_delete=models.CASCADE, related_name='client_profile'
    )
    avatar = models.ImageField(upload_to=client_avatar_upload_path, blank=True, null=True)
    address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Profil client'
        verbose_name_plural = 'Profils clients'

    def __str__(self):
        return f"Client: {self.user.full_name}"
