from rest_framework import generics
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated

from apps.users.models import ProviderProfile
from apps.users.permissions import IsProvider
from apps.users.serializers import UserDetailSerializer
from apps.users.serializers.profiles import ProviderProfileSerializer


class MeView(generics.RetrieveUpdateAPIView):
    """Profil de l'utilisateur connecté."""
    serializer_class = UserDetailSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class ProviderProfileUpdateView(generics.RetrieveUpdateAPIView):
    """[Prestataire] Mettre à jour son profil (bio, avatar, pièces justificatives)."""
    serializer_class = ProviderProfileSerializer
    permission_classes = [IsProvider]
    parser_classes = [MultiPartParser, FormParser]

    def get_object(self):
        return ProviderProfile.objects.get(user=self.request.user)
