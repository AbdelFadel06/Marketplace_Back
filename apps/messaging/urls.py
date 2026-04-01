from django.urls import path

from .views import BookingMessageView, ConversationListView, UnreadCountView

urlpatterns = [
    path('bookings/<int:booking_id>/messages/', BookingMessageView.as_view(), name='booking_messages'),
    path('messages/conversations/', ConversationListView.as_view(), name='conversations'),
    path('messages/unread/', UnreadCountView.as_view(), name='messages_unread'),
]
