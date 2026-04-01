from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    AdminClientListView,
    AdminDashboardView,
    AdminProviderListView,
    AdminProviderVerifyView,
    ClientDashboardView,
    ClientRegisterView,
    CustomTokenObtainPairView,
    MeView,
    ProviderDashboardView,
    ProviderDetailView,
    ProviderListView,
    ProviderProfileUpdateView,
    ProviderRegisterView,
)

urlpatterns = [
    # Auth
    path('auth/login/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/register/client/', ClientRegisterView.as_view(), name='client_register'),
    path('auth/register/provider/', ProviderRegisterView.as_view(), name='provider_register'),

    # Profil utilisateur connecté
    path('users/me/', MeView.as_view(), name='user_me'),

    # Profil prestataire (bio + pièces justificatives)
    path('provider/profile/', ProviderProfileUpdateView.as_view(), name='provider_profile'),

    # Dashboards
    path('dashboard/client/', ClientDashboardView.as_view(), name='client_dashboard'),
    path('dashboard/provider/', ProviderDashboardView.as_view(), name='provider_dashboard'),
    path('dashboard/admin/', AdminDashboardView.as_view(), name='admin_dashboard'),

    # Prestataires publics
    path('providers/', ProviderListView.as_view(), name='provider_list'),
    path('providers/<int:pk>/', ProviderDetailView.as_view(), name='provider_detail'),

    # Admin
    path('admin/providers/', AdminProviderListView.as_view(), name='admin_provider_list'),
    path('admin/providers/<int:pk>/verify/', AdminProviderVerifyView.as_view(), name='admin_provider_verify'),
    path('admin/clients/', AdminClientListView.as_view(), name='admin_client_list'),
]
