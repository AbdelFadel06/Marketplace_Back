from rest_framework import serializers

from apps.messaging.models import Message


class MessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source='sender.full_name', read_only=True)
    receiver_name = serializers.CharField(source='receiver.full_name', read_only=True)
    is_mine = serializers.SerializerMethodField()

    class Meta:
        model = Message
        fields = [
            'id', 'booking', 'content', 'is_read',
            'sender_name', 'receiver_name', 'is_mine',
            'created_at',
        ]
        read_only_fields = [
            'id', 'booking', 'is_read',
            'sender_name', 'receiver_name', 'is_mine',
            'created_at',
        ]

    def get_is_mine(self, obj):
        request = self.context.get('request')
        return request and obj.sender_id == request.user.id


class MessageCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ['content']

    def create(self, validated_data):
        validated_data['sender'] = self.context['request'].user
        validated_data['booking'] = self.context['booking']
        return super().create(validated_data)
