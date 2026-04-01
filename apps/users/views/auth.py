from drf_yasg.utils import swagger_auto_schema
from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView

from apps.users.serializers import (
    ClientRegisterSerializer,
    CustomTokenObtainPairSerializer,
    ProviderRegisterSerializer,
    UserDetailSerializer,
)


class CustomTokenObtainPairView(TokenObtainPairView):
    """Connexion — retourne access + refresh token avec infos utilisateur."""
    serializer_class = CustomTokenObtainPairSerializer


class ClientRegisterView(generics.CreateAPIView):
    """Inscription d'un nouveau client."""
    serializer_class = ClientRegisterSerializer
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        operation_summary="Inscription client",
        request_body=ClientRegisterSerializer,
        responses={201: UserDetailSerializer},
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserDetailSerializer(user).data, status=status.HTTP_201_CREATED)


class ProviderRegisterView(generics.CreateAPIView):
    """Inscription d'un nouveau prestataire.

    Les documents (id_document, expertise_proof) sont uploadés séparément
    via PATCH /api/users/me/ après inscription.
    """
    serializer_class = ProviderRegisterSerializer
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        operation_summary="Inscription prestataire",
        request_body=ProviderRegisterSerializer,
        responses={201: UserDetailSerializer},
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserDetailSerializer(user).data, status=status.HTTP_201_CREATED)
