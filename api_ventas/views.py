import logging

from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.http import HttpResponse
from django.shortcuts import render
from django.utils.decorators import method_decorator
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)
from drf_yasg.utils import swagger_auto_schema
from rest_framework import viewsets

from .forms import CategoriaForm, ProductoForm
from .models import Categoria, Producto
from .serializers import CategoriaSerializer, ProductoSerializer

logger = logging.getLogger('api_ventas.seguridad')


# ---------------------------------------------------------------------------
# Vista pública
# ---------------------------------------------------------------------------
def bienvenida(request):  # Pagina de bienvenida (única vista pública)
    # Variables y tipos de datos
    contexto = {
        'nombreProyecto': "API TIENDA ONLINE - Tiendita INACAP",
        'version': 1.0,
        'enMantenimiento': False,
    }
    return render(request, 'inicio.html', context=contexto)


def error404View(request, exception):
    html = """
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <title>PÁGINA NO ENCONTRADA (ERROR 404)</title>
        <style>
            body { font-family: Arial, sans-serif; text-align: center; padding: 50px; }
            h1 { color: #d9534f; }
            a { text-decoration: none; color: #0275d8; font-weight: bold; }
        </style>
    </head>
    <body>
        <h1>PÁGINA NO ENCONTRADA (ERROR 404)</h1>
        <p>La pagina que estas buscando no existe. Por favor, verifica la URL.</p>
        <p><a href="/">Volver a la página de inicio</a></p>
    </body>
    </html>
    """
    return HttpResponse(html, status=404)


def error403View(request, exception=None):
    """Acceso denegado: el usuario inició sesión pero no tiene el permiso requerido."""
    usuario = request.user.username if request.user.is_authenticated else 'anónimo'
    logger.warning('ACCESO DENEGADO (403): usuario="%s" ruta=%s', usuario, request.path)
    return render(request, '403.html', status=403)


# ---------------------------------------------------------------------------
# API REST (Evaluación 2)
# ---------------------------------------------------------------------------
@method_decorator(name='list', decorator=swagger_auto_schema(
    operation_summary='Listar categorías', operation_description='Requiere el permiso **view_categoria**.'))
@method_decorator(name='retrieve', decorator=swagger_auto_schema(
    operation_summary='Obtener una categoría', operation_description='Requiere el permiso **view_categoria**.'))
@method_decorator(name='create', decorator=swagger_auto_schema(
    operation_summary='Crear una categoría', operation_description='Requiere el permiso **add_categoria**.'))
@method_decorator(name='update', decorator=swagger_auto_schema(
    operation_summary='Reemplazar una categoría', operation_description='Requiere el permiso **change_categoria**.'))
@method_decorator(name='partial_update', decorator=swagger_auto_schema(
    operation_summary='Modificar parcialmente una categoría', operation_description='Requiere el permiso **change_categoria**.'))
@method_decorator(name='destroy', decorator=swagger_auto_schema(
    operation_summary='Eliminar una categoría',
    operation_description='Requiere el permiso **delete_categoria**. Elimina también sus productos (CASCADE).'))
class CategoriaViewSet(viewsets.ModelViewSet):
    """Gestión de las categorías de la tienda."""
    queryset = Categoria.objects.all().order_by('id')
    serializer_class = CategoriaSerializer


@method_decorator(name='list', decorator=swagger_auto_schema(
    operation_summary='Listar productos', operation_description='Requiere el permiso **view_producto**.'))
@method_decorator(name='retrieve', decorator=swagger_auto_schema(
    operation_summary='Obtener un producto', operation_description='Requiere el permiso **view_producto**.'))
@method_decorator(name='create', decorator=swagger_auto_schema(
    operation_summary='Crear un producto', operation_description='Requiere el permiso **add_producto**.'))
@method_decorator(name='update', decorator=swagger_auto_schema(
    operation_summary='Reemplazar un producto', operation_description='Requiere el permiso **change_producto**.'))
@method_decorator(name='partial_update', decorator=swagger_auto_schema(
    operation_summary='Modificar parcialmente un producto', operation_description='Requiere el permiso **change_producto**.'))
@method_decorator(name='destroy', decorator=swagger_auto_schema(
    operation_summary='Eliminar un producto', operation_description='Requiere el permiso **delete_producto**.'))
class ProductoViewSet(viewsets.ModelViewSet):
    """Gestión de los productos de la tienda."""
    queryset = Producto.objects.select_related('categoria').order_by('id')
    serializer_class = ProductoSerializer


# ---------------------------------------------------------------------------
# CRUD web de Categoría (vistas basadas en clases)
# Todas requieren inicio de sesión (LoginRequiredMixin) y además el permiso
# correspondiente (PermissionRequiredMixin):
#   - Sin sesión            -> redirige a /accounts/login/?next=...
#   - Con sesión sin permiso -> 403 Acceso denegado (plantilla 403.html)
# ---------------------------------------------------------------------------
class CategoriaListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'api_ventas.view_categoria'
    model = Categoria
    template_name = 'api_ventas/categoria_list.html'
    context_object_name = 'categorias'
    paginate_by = 10
    ordering = ['nombre']


class CategoriaDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    permission_required = 'api_ventas.view_categoria'
    model = Categoria
    template_name = 'api_ventas/categoria_detail.html'
    context_object_name = 'categoria'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['productos'] = self.object.productos.order_by('nombre')
        return context


class CategoriaCreateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    permission_required = 'api_ventas.add_categoria'
    model = Categoria
    form_class = CategoriaForm
    template_name = 'api_ventas/categoria_form.html'
    success_url = reverse_lazy('categoria_list')
    success_message = 'Categoría "%(nombre)s" creada correctamente.'


class CategoriaUpdateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    permission_required = 'api_ventas.change_categoria'
    model = Categoria
    form_class = CategoriaForm
    template_name = 'api_ventas/categoria_form.html'
    success_message = 'Categoría "%(nombre)s" actualizada correctamente.'

    def get_success_url(self):
        return reverse_lazy('categoria_detail', kwargs={'pk': self.object.pk})


class CategoriaDeleteView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, DeleteView):
    permission_required = 'api_ventas.delete_categoria'
    model = Categoria
    template_name = 'api_ventas/categoria_confirm_delete.html'
    context_object_name = 'categoria'
    success_url = reverse_lazy('categoria_list')

    def get_success_message(self, cleaned_data):
        return f'Categoría "{self.object.nombre}" eliminada correctamente.'


# ---------------------------------------------------------------------------
# CRUD web de Producto (vistas basadas en clases)
# ---------------------------------------------------------------------------
class ProductoListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'api_ventas.view_producto'
    model = Producto
    template_name = 'api_ventas/producto_list.html'
    context_object_name = 'productos'
    paginate_by = 10

    def get_queryset(self):
        queryset = Producto.objects.select_related('categoria').order_by('nombre')
        # Filtro opcional por categoría: /productos/?categoria=<id>
        categoria_id = self.request.GET.get('categoria')
        if categoria_id and categoria_id.isdigit():
            queryset = queryset.filter(categoria_id=categoria_id)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categorias'] = Categoria.objects.order_by('nombre')
        context['categoria_seleccionada'] = self.request.GET.get('categoria', '')
        return context


class ProductoDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    permission_required = 'api_ventas.view_producto'
    model = Producto
    template_name = 'api_ventas/producto_detail.html'
    context_object_name = 'producto'

    def get_queryset(self):
        return Producto.objects.select_related('categoria')


class ProductoCreateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    permission_required = 'api_ventas.add_producto'
    model = Producto
    form_class = ProductoForm
    template_name = 'api_ventas/producto_form.html'
    success_message = 'Producto "%(nombre)s" creado correctamente.'

    def get_initial(self):
        # Permite preseleccionar la categoría: /productos/nuevo/?categoria=<id>
        initial = super().get_initial()
        categoria_id = self.request.GET.get('categoria')
        if categoria_id and categoria_id.isdigit():
            initial['categoria'] = categoria_id
        return initial

    def get_success_url(self):
        return reverse_lazy('producto_detail', kwargs={'pk': self.object.pk})


class ProductoUpdateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    permission_required = 'api_ventas.change_producto'
    model = Producto
    form_class = ProductoForm
    template_name = 'api_ventas/producto_form.html'
    success_message = 'Producto "%(nombre)s" actualizado correctamente.'

    def get_success_url(self):
        return reverse_lazy('producto_detail', kwargs={'pk': self.object.pk})


class ProductoDeleteView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, DeleteView):
    permission_required = 'api_ventas.delete_producto'
    model = Producto
    template_name = 'api_ventas/producto_confirm_delete.html'
    context_object_name = 'producto'
    success_url = reverse_lazy('producto_list')

    def get_success_message(self, cleaned_data):
        return f'Producto "{self.object.nombre}" eliminado correctamente.'