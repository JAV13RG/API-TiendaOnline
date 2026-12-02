from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)
from rest_framework import viewsets

from .forms import CategoriaForm, ProductoForm
from .models import Categoria, Producto
from .serializers import CategoriaSerializer, ProductoSerializer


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


# ---------------------------------------------------------------------------
# API REST (Evaluación 2)
# ---------------------------------------------------------------------------
class CategoriaViewSet(viewsets.ModelViewSet):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer


class ProductoViewSet(viewsets.ModelViewSet):
    queryset = Producto.objects.all()
    serializer_class = ProductoSerializer


# ---------------------------------------------------------------------------
# CRUD web de Categoría (vistas basadas en clases)
# Todas requieren inicio de sesión: la única vista pública es la bienvenida.
# ---------------------------------------------------------------------------
class CategoriaListView(LoginRequiredMixin, ListView):
    model = Categoria
    template_name = 'api_ventas/categoria_list.html'
    context_object_name = 'categorias'
    paginate_by = 10
    ordering = ['nombre']


class CategoriaDetailView(LoginRequiredMixin, DetailView):
    model = Categoria
    template_name = 'api_ventas/categoria_detail.html'
    context_object_name = 'categoria'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['productos'] = self.object.productos.order_by('nombre')
        return context


class CategoriaCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Categoria
    form_class = CategoriaForm
    template_name = 'api_ventas/categoria_form.html'
    success_url = reverse_lazy('categoria_list')
    success_message = 'Categoría "%(nombre)s" creada correctamente.'


class CategoriaUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Categoria
    form_class = CategoriaForm
    template_name = 'api_ventas/categoria_form.html'
    success_message = 'Categoría "%(nombre)s" actualizada correctamente.'

    def get_success_url(self):
        return reverse_lazy('categoria_detail', kwargs={'pk': self.object.pk})


class CategoriaDeleteView(LoginRequiredMixin, SuccessMessageMixin, DeleteView):
    model = Categoria
    template_name = 'api_ventas/categoria_confirm_delete.html'
    context_object_name = 'categoria'
    success_url = reverse_lazy('categoria_list')

    def get_success_message(self, cleaned_data):
        return f'Categoría "{self.object.nombre}" eliminada correctamente.'


# ---------------------------------------------------------------------------
# CRUD web de Producto (vistas basadas en clases)
# ---------------------------------------------------------------------------
class ProductoListView(LoginRequiredMixin, ListView):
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


class ProductoDetailView(LoginRequiredMixin, DetailView):
    model = Producto
    template_name = 'api_ventas/producto_detail.html'
    context_object_name = 'producto'

    def get_queryset(self):
        return Producto.objects.select_related('categoria')


class ProductoCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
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


class ProductoUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Producto
    form_class = ProductoForm
    template_name = 'api_ventas/producto_form.html'
    success_message = 'Producto "%(nombre)s" actualizado correctamente.'

    def get_success_url(self):
        return reverse_lazy('producto_detail', kwargs={'pk': self.object.pk})


class ProductoDeleteView(LoginRequiredMixin, SuccessMessageMixin, DeleteView):
    model = Producto
    template_name = 'api_ventas/producto_confirm_delete.html'
    context_object_name = 'producto'
    success_url = reverse_lazy('producto_list')

    def get_success_message(self, cleaned_data):
        return f'Producto "{self.object.nombre}" eliminado correctamente.'
