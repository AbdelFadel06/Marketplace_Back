from django.urls import path

from .views import (
    AdminBookingListView,
    ClientBookingCancelView,
    ClientBookingDetailView,
    ClientBookingListCreateView,
    ClientBookingUpdateView,
    ProviderBookingListView,
    ProviderBookingStatusView,
)

urlpatterns = [
    # Client
    path('bookings/', ClientBookingListCreateView.as_view(), name='client_booking_list'),
    path('bookings/<int:pk>/', ClientBookingDetailView.as_view(), name='client_booking_detail'),
    path('bookings/<int:pk>/edit/', ClientBookingUpdateView.as_view(), name='client_booking_update'),
    path('bookings/<int:pk>/cancel/', ClientBookingCancelView.as_view(), name='client_booking_cancel'),

    # Prestataire
    path('provider/bookings/', ProviderBookingListView.as_view(), name='provider_booking_list'),
    path('provider/bookings/<int:pk>/status/', ProviderBookingStatusView.as_view(), name='provider_booking_status'),

    # Admin
    path('admin/bookings/', AdminBookingListView.as_view(), name='admin_booking_list'),
]
