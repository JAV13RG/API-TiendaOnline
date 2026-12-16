"""
Crea los grupos de usuarios y les asigna sus permisos.

Uso:
    python manage.py crear_grupos
    python manage.py crear_grupos --usuarios   # además crea usuarios de prueba

Es idempotente: se puede ejecutar varias veces sin duplicar nada.
Los permisos (view/add/change/delete) los genera Django automáticamente para
cada modelo al ejecutar "migrate".
"""
import os

from django.contrib.auth.models import Group, Permission, User
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError

MODELOS = ['categoria', 'producto']

# Grupo -> acciones permitidas sobre Categoría y Producto
GRUPOS = {
    'Administradores': ['view', 'add', 'change', 'delete'],
    'Vendedores': ['view', 'add', 'change'],
    'Consultores': ['view'],
}

# Permisos extra del grupo Administradores: gestionar usuarios y grupos en /admin/
PERMISOS_ADMIN_AUTH = [
    'view_user', 'add_user', 'change_user',
    'view_group', 'add_group', 'change_group',
    'view_permission',
]

# Usuarios de prueba (opcional, con --usuarios)
USUARIOS_DEMO = {
    'admin_tienda': 'Administradores',
    'vendedor': 'Vendedores',
    'consultor': 'Consultores',
}


class Command(BaseCommand):
    help = 'Crea los grupos Administradores, Vendedores y Consultores con sus permisos.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--usuarios',
            action='store_true',
            help='Crea también un usuario de prueba por grupo (contraseña desde DEMO_USER_PASSWORD en .env).',
        )

    def handle(self, *args, **options):
        # Asegura que existan los permisos aunque se ejecute justo después de migrate
        call_command('migrate', verbosity=0)

        for nombre_grupo, acciones in GRUPOS.items():
            grupo, creado = Group.objects.get_or_create(name=nombre_grupo)
            codenames = [f'{accion}_{modelo}' for accion in acciones for modelo in MODELOS]
            permisos = list(Permission.objects.filter(content_type__app_label='api_ventas', codename__in=codenames))
            if nombre_grupo == 'Administradores':
                permisos += list(Permission.objects.filter(
                    content_type__app_label='auth', codename__in=PERMISOS_ADMIN_AUTH))
            grupo.permissions.set(permisos)
            estado = 'creado' if creado else 'actualizado'
            self.stdout.write(self.style.SUCCESS(
                f'Grupo "{nombre_grupo}" {estado}: {", ".join(sorted(p.codename for p in permisos))}'
            ))

        if options['usuarios']:
            self._crear_usuarios()

    def _crear_usuarios(self):
        password = os.getenv('DEMO_USER_PASSWORD')
        if not password:
            raise CommandError('Define DEMO_USER_PASSWORD en el archivo .env para crear los usuarios de prueba.')

        for username, nombre_grupo in USUARIOS_DEMO.items():
            usuario, creado = User.objects.get_or_create(username=username)
            if creado:
                usuario.set_password(password)
            # El administrador de la tienda puede entrar al panel /admin/ para gestionar grupos
            usuario.is_staff = nombre_grupo == 'Administradores'
            usuario.save()
            usuario.groups.set([Group.objects.get(name=nombre_grupo)])
            estado = 'creado' if creado else 'ya existía (contraseña sin cambios)'
            self.stdout.write(f'  Usuario "{username}" -> {nombre_grupo}: {estado}')
