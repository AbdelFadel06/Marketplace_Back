from django.urls import path

from .views import (
    AdminCategoryDetailView,
    AdminCategoryView,
    CategoryListView,
    ProviderOfferDetailView,
    ProviderOfferListCreateView,
    ServiceOfferDetailView,
    ServiceOfferListView,
)

urlpatterns = [
    # Catalogue public
    path('categories/', CategoryListView.as_view(), name='category_list'),
    path('offers/', ServiceOfferListView.as_view(), name='offer_list'),
    path('offers/<int:pk>/', ServiceOfferDetailView.as_view(), name='offer_detail'),

    # Prestataire — gestion de ses offres
    path('provider/offers/', ProviderOfferListCreateView.as_view(), name='provider_offer_list'),
    path('provider/offers/<int:pk>/', ProviderOfferDetailView.as_view(), name='provider_offer_detail'),

    # Admin — gestion des catégories
    path('admin/categories/', AdminCategoryView.as_view(), name='admin_category_list'),
    path('admin/categories/<int:pk>/', AdminCategoryDetailView.as_view(), name='admin_category_detail'),
]
