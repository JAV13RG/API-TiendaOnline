from django.apps import AppConfig


class ApiVentasConfig(AppConfig):
    name = 'api_ventas'
    verbose_name = 'Tienda Online'

    def ready(self):
        # Conectar las señales de inicio/cierre de sesión
        from . import signals  # noqa: F401