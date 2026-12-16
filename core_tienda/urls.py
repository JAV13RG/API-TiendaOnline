from django.contrib import admin
from django.urls import path, include, re_path
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions

handler404 = 'api_ventas.views.error404View'  # Página no encontrada
handler403 = 'api_ventas.views.error403View'  # Acceso denegado por permisos

# Documentación automática de la API (drf-yasg)
schema_view = get_schema_view(
    openapi.Info(
        title='API Tienda Online',
        default_version='v1',
        description=(
            'API REST para la gestión de categorías y productos de la Tiendita INACAP.\n\n'
            '**Autenticación:** sesiones de Django. Inicia sesión con el botón *Django Login* '
            '(o en /accounts/login/) y luego usa *Try it out*.\n\n'
            '**Permisos:** cada operación exige el permiso del modelo '
            '(view, add, change o delete) asignado al usuario o a su grupo.'
        ),
        contact=openapi.Contact(name='Equipo Tienda Online'),
    ),
    public=True,  # La documentación es visible; las operaciones siguen protegidas
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path('admin/', admin.site.urls),
    # Inicio y cierre de sesión (vistas nativas de Django: /accounts/login/, /accounts/logout/)
    path('accounts/', include('django.contrib.auth.urls')),
    # Login/logout dentro de la API navegable de DRF
    path('api-auth/', include('rest_framework.urls')),
    # Documentación: Swagger, ReDoc y el esquema OpenAPI en JSON/YAML
    re_path(r'^swagger(?P<format>\.json|\.yaml)$', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    path('', include('api_ventas.urls')),
]