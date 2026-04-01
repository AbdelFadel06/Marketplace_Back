from decimal import Decimal

from django.utils import timezone
from rest_framework import serializers

from apps.services.serializers import ServiceOfferListSerializer
from apps.bookings.models import Booking


class BookingCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = [
            'offer', 'scheduled_at', 'address', 'city', 'notes', 'total_amount',
        ]

    def validate_offer(self, offer):
        if not offer.is_available:
            raise serializers.ValidationError("Cette offre n'est pas disponible actuellement.")
        if offer.provider == self.context['request'].user:
            raise serializers.ValidationError("Un prestataire ne peut pas réserver sa propre offre.")
        return offer

    def validate_scheduled_at(self, value):
        if value.date() < timezone.now().date():
            raise serializers.ValidationError("La date de prestation ne peut pas être dans le passé.")
        return value

    def create(self, validated_data):
        validated_data['client'] = self.context['request'].user
        return super().create(validated_data)


class BookingUpdateSerializer(serializers.ModelSerializer):
    """[Client] Modifier les détails d'une réservation (avant démarrage)."""

    class Meta:
        model = Booking
        fields = ['scheduled_at', 'address', 'city', 'notes']

    def validate_scheduled_at(self, value):
        if value.date() < timezone.now().date():
            raise serializers.ValidationError("La date de prestation ne peut pas être dans le passé.")
        return value

    def validate(self, attrs):
        if self.instance.status in ('in_progress', 'completed', 'cancelled', 'rejected'):
            raise serializers.ValidationError(
                "Impossible de modifier une réservation déjà démarrée, terminée ou annulée."
            )
        return attrs


class BookingSerializer(serializers.ModelSerializer):
    offer = ServiceOfferListSerializer(read_only=True)
    client_name = serializers.CharField(source='client.full_name', read_only=True)
    provider_name = serializers.CharField(
        source='offer.provider.full_name', read_only=True
    )

    class Meta:
        model = Booking
        fields = [
            'id', 'status',
            'scheduled_at', 'address', 'city', 'notes',
            'total_amount', 'platform_fee', 'provider_payout',
            'cancellation_reason',
            'offer', 'client_name', 'provider_name',
            'created_at', 'updated_at', 'completed_at',
        ]
        read_only_fields = [
            'status', 'platform_fee', 'provider_payout',
            'client_name', 'provider_name',
            'created_at', 'updated_at', 'completed_at',
        ]


class BookingStatusUpdateSerializer(serializers.ModelSerializer):
    """Utilisé par le prestataire pour accepter/refuser/terminer."""

    VALID_TRANSITIONS = {
        'requested': ['accepted', 'rejected'],
        'accepted': ['in_progress', 'cancelled'],
        'in_progress': ['completed', 'cancelled'],
    }

    class Meta:
        model = Booking
        fields = ['status', 'cancellation_reason']

    def validate(self, attrs):
        current_status = self.instance.status
        new_status = attrs.get('status', current_status)
        allowed = self.VALID_TRANSITIONS.get(current_status, [])

        if new_status != current_status and new_status not in allowed:
            raise serializers.ValidationError(
                f"Transition invalide : {current_status} → {new_status}. "
                f"Transitions autorisées : {allowed}"
            )

        if new_status in ('cancelled', 'rejected') and not attrs.get('cancellation_reason'):
            raise serializers.ValidationError(
                {"cancellation_reason": "Une raison est requise pour annuler ou refuser."}
            )

        # Vérification de la date avant de démarrer
        if new_status == 'in_progress':
            if self.instance.scheduled_at.date() > timezone.now().date():
                raise serializers.ValidationError(
                    f"Impossible de démarrer avant le jour prévu "
                    f"({self.instance.scheduled_at.strftime('%d/%m/%Y')})."
                )

        return attrs
