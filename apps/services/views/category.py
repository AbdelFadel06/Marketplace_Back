from rest_framework import generics
from rest_framework.permissions import AllowAny

from apps.users.permissions import IsAdminUser
from apps.services.models import ServiceCategory
from apps.services.serializers import ServiceCategorySerializer


class CategoryListView(generics.ListAPIView):
    """Liste des catégories de services actives."""
    serializer_class = ServiceCategorySerializer
    permission_classes = [AllowAny]
    pagination_class = None
    queryset = ServiceCategory.objects.filter(is_active=True)


class AdminCategoryView(generics.ListCreateAPIView):
    """[Admin] Créer et lister toutes les catégories."""
    serializer_class = ServiceCategorySerializer
    permission_classes = [IsAdminUser]
    pagination_class = None
    queryset = ServiceCategory.objects.all()


class AdminCategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    """[Admin] Modifier ou supprimer une catégorie."""
    serializer_class = ServiceCategorySerializer
    permission_classes = [IsAdminUser]
    queryset = ServiceCategory.objects.all()
