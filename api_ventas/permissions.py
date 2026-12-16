"""
Permisos personalizados de la API REST.

DjangoModelPermissions (de DRF) exige los permisos add/change/delete del modelo
para POST, PUT/PATCH y DELETE, pero deja pasar las lecturas (GET) a cualquier
usuario autenticado. Esta versión también exige el permiso "view_<modelo>"
para leer, de modo que la API respeta exactamente los mismos permisos que el
CRUD web y el panel de administración.
"""
from rest_framework.permissions import DjangoModelPermissions


class PermisosModeloEstrictos(DjangoModelPermissions):
    perms_map = {
        'GET': ['%(app_label)s.view_%(model_name)s'],
        'OPTIONS': ['%(app_label)s.view_%(model_name)s'],
        'HEAD': ['%(app_label)s.view_%(model_name)s'],
        'POST': ['%(app_label)s.add_%(model_name)s'],
        'PUT': ['%(app_label)s.change_%(model_name)s'],
        'PATCH': ['%(app_label)s.change_%(model_name)s'],
        'DELETE': ['%(app_label)s.delete_%(model_name)s'],
    }
