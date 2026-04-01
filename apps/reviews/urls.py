from django.urls import path

from .views import MyReviewsView, ProviderReviewListView, ReviewCreateView, ReviewReplyView

urlpatterns = [
    # Client
    path('reviews/', ReviewCreateView.as_view(), name='review_create'),
    path('reviews/mine/', MyReviewsView.as_view(), name='my_reviews'),

    # Public — avis d'un prestataire
    path('providers/<int:provider_id>/reviews/', ProviderReviewListView.as_view(), name='provider_reviews'),

    # Prestataire — répondre à un avis
    path('reviews/<int:review_id>/reply/', ReviewReplyView.as_view(), name='review_reply'),
]
