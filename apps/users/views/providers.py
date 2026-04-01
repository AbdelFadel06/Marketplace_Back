from django.db.models import Q, Sum
from django.utils import timezone
from drf_yasg.utils import swagger_auto_schema
from rest_framework import generics
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.users.models import CustomUser, ProviderProfile
from apps.users.permissions import IsAdminUser
from apps.users.serializers import ProviderPublicSerializer, ProviderVerificationSerializer


class ProviderListView(generics.ListAPIView):
    """Liste publique des prestataires vérifiés."""
    serializer_class = ProviderPublicSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return CustomUser.objects.filter(
            role=CustomUser.Role.PROVIDER,
            provider_profile__verification_status='verified',
        ).select_related('provider_profile')


class ProviderDetailView(generics.RetrieveAPIView):
    """Fiche publique d'un prestataire."""
    serializer_class = ProviderPublicSerializer
    permission_classes = [AllowAny]
    lookup_field = 'pk'

    def get_queryset(self):
        return CustomUser.objects.filter(
            role=CustomUser.Role.PROVIDER,
            provider_profile__verification_status='verified',
        ).select_related('provider_profile')


class AdminProviderListView(APIView):
    """[Admin] Liste de tous les prestataires (tous statuts) avec contact et total généré."""
    permission_classes = [IsAdminUser]

    def get(self, request):
        providers = (
            CustomUser.objects.filter(role=CustomUser.Role.PROVIDER)
            .select_related('provider_profile')
            .annotate(
                total_generated=Sum(
                    'offers__bookings__provider_payout',
                    filter=Q(offers__bookings__status='completed'),
                )
            )
            .order_by('first_name')
        )

        def build_absolute(path):
            if not path:
                return None
            if str(path).startswith('http'):
                return str(path)
            return request.build_absolute_uri(str(path))

        data = []
        for p in providers:
            pp = getattr(p, 'provider_profile', None)
            data.append({
                'id': p.id,
                'first_name': p.first_name,
                'last_name': p.last_name,
                'email': p.email,
                'phone': p.phone,
                'total_generated': float(p.total_generated or 0),
                'provider_profile': {
                    'avg_rating': str(pp.avg_rating) if pp else '0',
                    'total_completed_bookings': pp.total_completed_bookings if pp else 0,
                    'verification_status': pp.verification_status if pp else 'pending',
                    'id_document': build_absolute(pp.id_document) if pp else None,
                    'expertise_proof': build_absolute(pp.expertise_proof) if pp else None,
                } if pp else None,
            })
        return Response(data)


class AdminProviderVerifyView(generics.UpdateAPIView):
    """[Admin] Changer le statut de vérification d'un prestataire."""
    serializer_class = ProviderVerificationSerializer
    permission_classes = [IsAdminUser]
    queryset = ProviderProfile.objects.all()

    def get_object(self):
        return ProviderProfile.objects.get(user_id=self.kwargs['pk'])

    @swagger_auto_schema(operation_summary="[Admin] Vérifier/suspendre un prestataire")
    def patch(self, request, *args, **kwargs):
        profile = self.get_object()
        serializer = self.get_serializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        if serializer.validated_data.get('verification_status') == 'verified':
            serializer.validated_data['verified_at'] = timezone.now()
        serializer.save()
        return Response(serializer.data)


class AdminClientListView(APIView):
    """[Admin] Liste de tous les clients avec total dépensé."""
    permission_classes = [IsAdminUser]

    def get(self, request):
        clients = (
            CustomUser.objects.filter(role=CustomUser.Role.CLIENT)
            .annotate(
                total_spent=Sum(
                    'bookings_as_client__transactions__amount',
                    filter=Q(
                        bookings_as_client__transactions__status='approved',
                        bookings_as_client__transactions__transaction_type='payment',
                    ),
                )
            )
            .order_by('-total_spent', 'first_name')
        )

        data = [
            {
                'id': c.id,
                'first_name': c.first_name,
                'last_name': c.last_name,
                'email': c.email,
                'phone': getattr(c, 'phone', ''),
                'date_joined': c.date_joined,
                'total_spent': float(c.total_spent or 0),
            }
            for c in clients
        ]
        return Response(data)
