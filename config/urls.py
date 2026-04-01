from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework.permissions import AllowAny

schema_view = get_schema_view(
    openapi.Info(
        title="MarketPlace API",
        default_version='v1',
        description=(
            "API de la plateforme de mise en relation prestataires/clients "
            "pour services à domicile (lessive, nettoyage…) au Bénin.\n\n"
            "**Authentification** : Bearer JWT — obtenez votre token via `/api/auth/login/`."
        ),
        contact=openapi.Contact(email="contact@marketplace.bj"),
        license=openapi.License(name="Propriétaire"),
    ),
    public=True,
    permission_classes=[AllowAny],
)

urlpatterns = [
    # Admin Django
    path('django-admin/', admin.site.urls),

    # Swagger & ReDoc
    path('api/docs/', schema_view.with_ui('swagger', cache_timeout=0), name='swagger_ui'),
    path('api/redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='redoc'),
    path('api/docs/json/', schema_view.without_ui(cache_timeout=0), name='swagger_json'),

    # API v1
    path('api/', include('apps.users.urls')),
    path('api/', include('apps.services.urls')),
    path('api/', include('apps.bookings.urls')),
    path('api/', include('apps.reviews.urls')),
    path('api/', include('apps.messaging.urls')),
    path('api/', include('apps.payments.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
