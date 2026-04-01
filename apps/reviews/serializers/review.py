from rest_framework import serializers

from apps.reviews.models import Review, ReviewReply


class ReviewReplySerializer(serializers.ModelSerializer):
    provider_name = serializers.CharField(source='provider.full_name', read_only=True)

    class Meta:
        model = ReviewReply
        fields = ['id', 'reply', 'provider_name', 'created_at', 'updated_at']
        read_only_fields = ['id', 'provider_name', 'created_at', 'updated_at']


class ReviewSerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(source='client.full_name', read_only=True)
    reply = ReviewReplySerializer(read_only=True)

    class Meta:
        model = Review
        fields = [
            'id', 'booking', 'rating', 'comment',
            'client_name', 'reply',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'client_name', 'reply', 'created_at', 'updated_at']

    def validate_booking(self, booking):
        request = self.context['request']
        # Seul le client de la réservation peut laisser un avis
        if booking.client != request.user:
            raise serializers.ValidationError(
                "Vous ne pouvez laisser un avis que sur vos propres réservations."
            )
        # La réservation doit être terminée
        if booking.status != 'completed':
            raise serializers.ValidationError(
                "Vous ne pouvez laisser un avis qu'après la complétion de la prestation."
            )
        # Un seul avis par réservation
        if hasattr(booking, 'review'):
            raise serializers.ValidationError(
                "Un avis a déjà été soumis pour cette réservation."
            )
        return booking

    def create(self, validated_data):
        validated_data['client'] = self.context['request'].user
        validated_data['provider'] = validated_data['booking'].offer.provider
        return super().create(validated_data)


class ReviewReplyCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReviewReply
        fields = ['reply']

    def create(self, validated_data):
        validated_data['provider'] = self.context['request'].user
        validated_data['review'] = self.context['review']
        return super().create(validated_data)
