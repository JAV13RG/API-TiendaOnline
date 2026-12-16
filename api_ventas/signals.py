"""
Señales de autenticación.

Registran en la consola del servidor cada inicio de sesión, cierre de sesión e
intento fallido, y muestran un mensaje al usuario en la interfaz web.
"""
import logging

from django.contrib import messages
from django.contrib.auth.signals import (
    user_logged_in,
    user_logged_out,
    user_login_failed,
)
from django.dispatch import receiver

logger = logging.getLogger('api_ventas.seguridad')


def _ip(request):
    if request is None:
        return '-'
    return request.META.get('REMOTE_ADDR', '-')


@receiver(user_logged_in)
def registrar_login(sender, request, user, **kwargs):
    grupos = ', '.join(user.groups.values_list('name', flat=True)) or 'sin grupo'
    logger.info('LOGIN exitoso: usuario="%s" grupos=[%s] ip=%s', user.username, grupos, _ip(request))
    if request is not None:
        messages.success(request, f'Bienvenido/a, {user.username}. Sesión iniciada correctamente.', fail_silently=True)


@receiver(user_logged_out)
def registrar_logout(sender, request, user, **kwargs):
    nombre = user.username if user else 'anónimo'
    logger.info('LOGOUT: usuario="%s" ip=%s', nombre, _ip(request))
    if request is not None:
        messages.info(request, 'Sesión cerrada correctamente.', fail_silently=True)


@receiver(user_login_failed)
def registrar_login_fallido(sender, credentials, request=None, **kwargs):
    logger.warning('LOGIN fallido: usuario="%s" ip=%s', credentials.get('username', '?'), _ip(request))
